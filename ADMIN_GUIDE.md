# Admin Panel Guide

## Making a User an Admin

To grant admin access to a user, run the `make_admin.py` script:

```bash
python make_admin.py <user_email>
```

**Example:**
```bash
python make_admin.py alice.j@example.com
```

This will set the `admin_access` field to `TRUE` for that user.

Alternatively, you can do it directly in MySQL:
```sql
UPDATE Users SET admin_access = TRUE WHERE email = 'alice.j@example.com';
```

## Admin Features

Once logged in as an admin, you'll see:
- **Admin Panel** link in the navigation bar
- **Admin** badge next to your name
- Access to the admin dashboard

### Admin Dashboard (`/admin`)
- View system statistics:
  - Total Movies
  - Upcoming Shows
  - Confirmed Bookings
  - Total Users
  - Total Revenue
- View recent bookings
- Quick access to management pages

### Manage Movies (`/admin/movies`)
- View all movies in the system
- **Add New Movie**: Click "Add New Movie" button
  - Fill in: Title, Genre, Language, Duration, Release Date
  - Check "Available in 3D" if applicable
- **Delete Movie**: Click delete button (will also delete associated shows)

### Manage Shows (`/admin/shows`)
- View all shows with details
- **Add New Show**: 
  - Select Movie
  - Select Screen (Theatre and Screen Number)
  - Set Show Date and Time
  - Set Ticket Price
- **Cancel Show**: Click cancel button
  - This will cancel all bookings for that show
  - All bookings will be automatically refunded using the stored procedure
  - The show will be deleted

### Manage Theatres (`/admin/theatres`)
- View all theatres/cinemas
- See theatre details (location, screens, contact)

## Admin Workflow

1. **Add a Movie:**
   - Go to Admin Panel → Manage Movies
   - Click "Add New Movie"
   - Fill in movie details
   - Save

2. **Add Shows for the Movie:**
   - Go to Admin Panel → Manage Shows
   - Fill in the "Add New Show" form
   - Select the movie you just added
   - Choose a screen, date, time, and price
   - Save

3. **Users Can Now Book:**
   - The new movie and shows will appear on the home page
   - Users can browse, select seats, and book tickets

4. **Cancel a Show (if needed):**
   - Go to Manage Shows
   - Click "Cancel" on the show
   - All bookings will be automatically cancelled and refunded

## Security

- Only users with `admin_access = TRUE` can access admin routes
- Admin routes are protected with `@admin_required` decorator
- Regular users cannot access admin pages even if they know the URLs

## Notes

- When you cancel a show, the stored procedure `ProcessBookingCancellation` is called for each booking
- This ensures proper refund processing and seat count updates
- Deleted movies will cascade delete their shows (due to foreign key constraints)
- All admin actions are logged in the database

---

**Enjoy managing your Movie Ticket Booking System!** 

