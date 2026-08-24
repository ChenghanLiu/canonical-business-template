# Synthetic Raw Requirements: Community Equipment Rental

This is a small synthetic example for Requirement Compiler v1. It is not a customer project.

Build a community equipment rental system. Visitors can browse equipment. Members can register, log in, book available equipment, cancel eligible bookings, view their profile, and submit feedback. Staff can approve pickup and return. Admins manage equipment, categories, announcements, banners, members, staff, and media.

Equipment has name, category, description, daily price, deposit amount, stock count, cover image, gallery images, and status. Members should not be able to book more units than available. The system should prevent double booking and keep inventory non-negative.

Bookings start as pending payment, become paid after wallet payment, become approved when staff confirms pickup, and become completed when staff confirms return. Members can cancel before pickup. Refund rules are not fully specified.

Use Docker for local deployment. The system should use the Golden Master UI and look friendly but operational. Uploaded images must persist after restart.
