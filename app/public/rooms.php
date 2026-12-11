<?php
/**
 * CSE 301 Database Management - Fall 2026 - Group02
 * Hotel Chain Reservation System - Room Availability Search & Booking
 * Members:
 *   Emre Ayan          - 230610049
 *   Duha Tutal         - 230610012
 *   Kerem Bilginer     - 230610014
 *   Emirhan Coban      - 230610001
 *   Kardelen Bayraktar - 230610053
 */
require_once __DIR__ . '/../includes/db.php';
require_once __DIR__ . '/../includes/auth.php';
require_login();

$hotels = call_sp('sp_list_hotels', ['', 100, 0]);
$hotelId  = (int)($_GET['hotel_id'] ?? ($_POST['hotel_id'] ?? 1));
$checkIn  = $_GET['check_in']  ?? ($_POST['check_in']  ?? '2026-12-20');
$checkOut = $_GET['check_out'] ?? ($_POST['check_out'] ?? '2026-12-23');
$capacity = (int)($_GET['capacity'] ?? ($_POST['capacity'] ?? 2));
$page     = max(1, (int)($_GET['page'] ?? 1));
$limit    = 15;
$offset   = ($page - 1) * $limit;

$message = '';
$error = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['book_room_id'])) {
    $roomId  = (int)$_POST['book_room_id'];
    $guestId = current_role() === 'guest' ? (int)$_SESSION['user_id'] : (int)($_POST['guest_id'] ?? 1);
    $staffId = current_role() === 'guest' ? null : (int)$_SESSION['user_id'];
    try {
        $created = call_sp('sp_create_reservation', [$guestId, $staffId, $roomId, $checkIn, $checkOut]);
        if (!empty($created)) {
            $r = $created[0];
            $message = "Reservation #{$r['reservation_id']} created! Status: {$r['status']}, Trigger-calculated Total Amount: \${$r['total_amount']}.";
        }
    } catch (PDOException $e) {
        $error = 'Booking failed: ' . $e->getMessage();
    }
}

$rooms = [];
if ($checkOut > $checkIn) {
    $rooms = call_sp('sp_search_available_rooms', [$hotelId, $checkIn, $checkOut, $capacity, $limit, $offset]);
} else {
    $error = 'Check-out date must be after check-in date.';
}

$pageTitle = 'Search Available Rooms';
require_once __DIR__ . '/../includes/header.php';
?>
<div class="card">
    <h2>Search Available Rooms (<code>sp_search_available_rooms</code>)</h2>
    <?php if ($message): ?><div class="alert alert-success"><?= h($message) ?></div><?php endif; ?>
    <?php if ($error): ?><div class="alert alert-error"><?= h($error) ?></div><?php endif; ?>
    <form method="get" class="form-row">
        <div class="form-group">
            <label>Hotel</label>
            <select name="hotel_id">
                <option value="0">-- All Hotels --</option>
                <?php foreach ($hotels as $ht): ?>
                    <option value="<?= (int)$ht['hotel_id'] ?>" <?= $hotelId === (int)$ht['hotel_id'] ? 'selected' : '' ?>>
                        <?= h($ht['name']) ?> (<?= h($ht['city']) ?>)
                    </option>
                <?php endforeach; ?>
            </select>
        </div>
        <div class="form-group">
            <label>Check-In</label>
            <input type="date" name="check_in" value="<?= h($checkIn) ?>" required>
        </div>
        <div class="form-group">
            <label>Check-Out</label>
            <input type="date" name="check_out" value="<?= h($checkOut) ?>" required>
        </div>
        <div class="form-group">
            <label>Min Guests</label>
            <input type="number" name="capacity" min="1" max="10" value="<?= $capacity ?>">
        </div>
        <div><button type="submit">Search</button></div>
    </form>
</div>

<div class="card">
    <h3>Available Rooms (<?= count($rooms) ?> shown on page <?= $page ?>)</h3>
    <?php if (empty($rooms)): ?>
        <p>No available rooms match your criteria.</p>
    <?php else: ?>
    <table>
        <thead>
            <tr>
                <th>Room #</th>
                <th>Hotel</th>
                <th>Type &amp; Capacity</th>
                <th>Amenities</th>
                <th>Rate / Night</th>
                <th>Est. Total</th>
                <th>Action</th>
            </tr>
        </thead>
        <tbody>
            <?php foreach ($rooms as $rm): ?>
            <tr>
                <td><strong><?= h($rm['room_number']) ?></strong> (Floor <?= (int)$rm['floor'] ?>)</td>
                <td><?= h($rm['hotel_name']) ?><br><small><?= h($rm['city']) ?></small></td>
                <td><?= h($rm['type_name']) ?> (Max <?= (int)$rm['capacity'] ?>)</td>
                <td><small><?= h($rm['amenities']) ?></small></td>
                <td>$<?= number_format((float)$rm['base_price'], 2) ?></td>
                <td><strong>$<?= number_format((float)$rm['estimated_total'], 2) ?></strong></td>
                <td>
                    <form method="post" style="display:flex;gap:6px;align-items:center;">
                        <input type="hidden" name="book_room_id" value="<?= (int)$rm['room_id'] ?>">
                        <input type="hidden" name="hotel_id" value="<?= $hotelId ?>">
                        <input type="hidden" name="check_in" value="<?= h($checkIn) ?>">
                        <input type="hidden" name="check_out" value="<?= h($checkOut) ?>">
                        <input type="hidden" name="capacity" value="<?= $capacity ?>">
                        <?php if (current_role() !== 'guest'): ?>
                            <input type="number" name="guest_id" value="1" min="1" style="width:70px;" title="Guest ID">
                        <?php endif; ?>
                        <button type="submit" class="btn-success btn-sm">Book</button>
                    </form>
                </td>
            </tr>
            <?php endforeach; ?>
        </tbody>
    </table>
    <?php endif; ?>
</div>
<?php require_once __DIR__ . '/../includes/footer.php'; ?>
