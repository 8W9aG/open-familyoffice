"""Hourly snapshots of the order books of Coinbase, Kalshi and Polymarket (#2648).

No venue gives a free history of its books, so the hourly tick records them as they are:

- :mod:`~open_familyoffice.order_books.venues` reads the books of each venue.
- :mod:`~open_familyoffice.order_books.snapshots` chooses the books, and keeps and reads the rows.
"""
