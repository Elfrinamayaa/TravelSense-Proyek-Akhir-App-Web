from flask import Blueprint, request, redirect, url_for, flash, session
from database.db import get_db_connection
from utils.sentiment import predict_sentiment
from utils.telegram_bot import notify_new_review, notify_review_deleted

reviews = Blueprint('reviews', __name__)


# ==========================================
# HELPER: HALAMAN TUJUAN SETELAH SUBMIT
# ==========================================
# Form di halaman detail destinasi mengirim field "next"
# supaya user kembali ke halaman detail, bukan ke /reviews.
# Hanya alamat internal (diawali "/") yang diterima.
def back_to_form():

    next_url = request.form.get('next', '').strip()

    if next_url.startswith('/') and not next_url.startswith('//'):
        return redirect(next_url)

    return redirect(url_for('reviews'))


# ==========================================
# INITIALIZE REVIEWS TABLE
# ==========================================
def init_reviews_table():

    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            destination_name TEXT NOT NULL,
            rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
            review_text TEXT NOT NULL,
            sentiment TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


# ==========================================
# SUBMIT REVIEW
# ==========================================
@reviews.route('/submit-review', methods=['POST'])
def submit_review():

    # ======================================
    # CHECK LOGIN
       # ======================================
    username = session.get('username')

    if not username:
        flash('Please login before submitting a review.', 'error')
        return redirect(url_for('auth.login'))


    # ======================================
    # GET FORM DATA
    # ======================================
    destination_name = request.form.get(
        'destination_name', ''
    ).strip()

    rating = request.form.get(
        'rating', ''
    ).strip()

    review_text = request.form.get(
        'review_text', ''
    ).strip()


    # ======================================
    # VALIDATION
    # ======================================
    if not destination_name or not rating or not review_text:

        flash('Please complete all fields.', 'error')
        return back_to_form()


    if len(review_text) < 10:

        flash(
            'Review must contain at least 10 characters.',
            'error'
        )

        return back_to_form()


    if len(review_text) > 1000:

        flash(
            'Review cannot exceed 1000 characters.',
            'error'
        )

        return back_to_form()


    # ======================================
    # VALIDATE RATING
    # ======================================
    try:

        rating = int(rating)

        if rating < 1 or rating > 5:

            flash('Rating must be between 1 and 5.', 'error')
            return back_to_form()

    except ValueError:

        flash('Invalid rating.', 'error')
        return back_to_form()


    # ======================================
    # PREDICT SENTIMENT
    # ======================================
    try:

        sentiment_result = predict_sentiment(review_text)

        print("\n===== REVIEW SENTIMENT ANALYSIS =====")
        print("Username:", username)
        print("Destination:", destination_name)
        print("Review:", review_text)
        print("Sentiment:", sentiment_result)

    except Exception as e:

        print("Sentiment prediction error:", e)

        # ==================================
        # FALLBACK BERDASARKAN RATING
        # (dipakai kalau model sentimen error)
        # ==================================
        if rating >= 4:
            sentiment_result = "Positive"
        elif rating == 3:
            sentiment_result = "Neutral"
        else:
            sentiment_result = "Negative"

        print("Fallback sentiment (by rating):", sentiment_result)


    # ======================================
    # SAVE REVIEW TO DATABASE
    # ======================================
    conn = get_db_connection()

    conn.execute("""
        INSERT INTO reviews (
            username,
            destination_name,
            rating,
            review_text,
            sentiment
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        username,
        destination_name,
        rating,
        review_text,
        sentiment_result
    ))

    conn.commit()
    conn.close()


    # ======================================
    # NOTIFIKASI TELEGRAM KE ADMIN
    # ======================================
    notify_new_review(username, destination_name, rating, review_text)


    # ======================================
    # SUCCESS
    # ======================================
    flash(
        f'Review submitted successfully! Sentiment: {sentiment_result}',
        'success'
    )

    return back_to_form()


# ==========================================
# DELETE REVIEW
# ==========================================
@reviews.route('/delete-review/<int:review_id>', methods=['POST'])
def delete_review(review_id):

    # ======================================
    # CHECK LOGIN
       # ======================================
    username = session.get('username')

    if not username:

        flash('Please login first.', 'error')
        return redirect(url_for('auth.login'))


    # ======================================
    # CHECK REVIEW
    # ======================================
    conn = get_db_connection()

    review = conn.execute("""
        SELECT *
        FROM reviews
        WHERE id = ?
    """, (review_id,)).fetchone()


    if review is None:

        conn.close()

        flash('Review not found.', 'error')
        return redirect(url_for('reviews'))


    # ======================================
    # CHECK OWNER
    # ======================================
    if review['username'] != username:

        conn.close()

        flash(
            'You cannot delete another user review.',
            'error'
        )

        return redirect(url_for('reviews'))


    # ======================================
    # DELETE REVIEW
    # ======================================
    conn.execute("""
        DELETE FROM reviews
        WHERE id = ?
    """, (review_id,))

    conn.commit()
    conn.close()


    # ======================================
    # NOTIFIKASI TELEGRAM KE ADMIN
    # ======================================
    notify_review_deleted(review['destination_name'], review['username'], username)


    # ======================================
    # SUCCESS
    # ======================================
    flash('Review deleted successfully.', 'success')

    return redirect(url_for('reviews'))