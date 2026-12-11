<?php
/**
 * CSE 301 Database Management - Fall 2026 - Group02
 * Hotel Chain Reservation System - Reservation Detail, Check-In/Out, Services, Payments & Reviews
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

$resId = (int)($_GET['id'] ?? $_POST['reservation_id'] ?? 0);
if ($resId <= 0) {
    header('Location: /reservations.php');
    exit;
}

$message = '';
$error = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $action = $_POST['action'] ?? '';
    try {
        if ($action === 'checkin' && in_array(current_role(), ['admin', 'receptionist'], true)) {
            $out = call_sp('sp_checkin_reservation', [$resId, (int)$_SESSION['user_id']]);
            $message = "Check-in completed for Reservation #{$resId}. Room statuses: " . ($out[0]['room_statuses'] ?? 'occupied');
        } elseif ($action === 'checkout' && in_array(current_role(), ['admin', 'receptionist'], true)) {
            $out = call_sp('sp_checkout_reservation', [$resId, (int)$_SESSION['user_id']]);
            $message = "Check-out completed for Reservation #{$resId}. Room statuses: " . ($out[0]['room_statuses'] ?? 'available');
        } elseif ($action === 'cancel') {
            call_sp('sp_cancel_reservation', [$resId]);
            $message = "Reservation #{$resId} has been cancelled.";
        } elseif ($action === 'order_service') {
            $serviceId = (int)$_POST['service_id'];
            $quantity  = max(1, (int)$_POST['quantity']);
            $orderDate = $_POST['order_date'] ?: date('Y-m-d');
            $out = call_sp('sp_order_service', [$resId, $serviceId, $quantity, $orderDate]);
            $newTotal = $out[0]['total_amount'] ?? '';
            $message = "Service ordered! Trigger automatically updated Reservation Total Amount to \${$newTotal}.";
        } elseif ($action === 'record_payment' && in_array(current_role(), ['admin', 'receptionist'], true)) {
            $amount = (float)$_POST['amount'];
            $method = $_POST['method'] ?? 'credit_card';
            $pDate  = $_POST['payment_date'] ?: date('Y-m-d');
            $out = call_sp('sp_record_payment', [$resId, $amount, $method, $pDate]);
            $rem = $out[0]['remaining_balance'] ?? '';
            $message = "Payment of \${$amount} recorded ({$method}). Remaining balance: \${$rem}.";
        } elseif ($action === 'submit_review') {
            $rating  = (int)$_POST['rating'];
            $comment = trim($_POST['comment'] ?? '');
            $rDate   = $_POST['review_date'] ?: date('Y-m-d');
            call_sp('sp_submit_review', [$resId, $rating, $comment, $rDate]);
            $message = "Review submitted successfully (Rating: {$rating}/5).";
        }
    } catch (PDOException $e) {
        $error = 'Database error: ' . $e->getMessage();
    }
}

$details = call_sp('sp_get_reservation_detail', [$resId]);
if (empty($details)) {
    echo 'Reservation not found.';
    exit;
}
$res = $details[0];

// Guests may only view their own reservations
if (current_role() === 'guest' && (int)$res['guest_id'] !== (int)$_SESSION['user_id']) {
    http_response_code(403);
    echo '403 Forbidden: You can only view your own reservations.';
    exit;
}

$servicesOrdered = call_sp('sp_get_reservation_services', [$resId]);
$hotelServices   = call_sp('sp_get_hotel_services', [(int)$res['hotel_id']]);
$payments        = call_sp('sp_get_reservation_payments', [$resId]);

$pageTitle = "Reservation #{$resId}";
require_once __DIR__ . '/../includes/header.php';
?>
<div class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
        <h2>Reservation #<?= (int)$res['reservation_id'] ?> &mdash; <span class="status-pill status-<?= h($res['status']) ?>"><?= h($res['status']) ?></span></h2>
        <a class="btn btn-secondary btn-sm" href="/reservations.php">&larr; Back to Reservations</a>
    </div>
    <?php if ($message): ?><div class="alert alert-success"><?= h($message) ?></div><?php endif; ?>
    <?php if ($error): ?><div class="alert alert-error"><?= h($error) ?></div><?php endif; ?>

    <div class="grid-3" style="margin-bottom:16px;">
        <div class="stat-box">
            <div class="stat-label">Guest &amp; Hotel</div>
            <div><strong><?= h($res['guest_name']) ?></strong> (<?= h($res['email']) ?>)</div>
            <div><?= h($res['hotel_name']) ?>, <?= h($res['city']) ?></div>
            <div>Rooms: <strong><?= h($res['rooms']) ?></strong></div>
        </div>
        <div class="stat-box">
            <div class="stat-label">Stay Period</div>
            <div class="stat-value" style="font-size:1.1rem;"><?= h($res['check_in']) ?> &rarr; <?= h($res['check_out']) ?></div>
        </div>
        <div class="stat-box">
            <div class="stat-label">Billing Summary</div>
            <div>Total: <strong>$<?= number_format((float)$res['total_amount'], 2) ?></strong></div>
            <div>Paid: $<?= number_format((float)$res['paid_amount'], 2) ?></div>
            <div>Remaining: <strong>$<?= number_format((float)$res['remaining_balance'], 2) ?></strong></div>
        </div>
    </div>

    <div style="display:flex;gap:10px;flex-wrap:wrap;">
        <?php if (in_array(current_role(), ['admin', 'receptionist'], true) && $res['status'] === 'confirmed'): ?>
            <form method="post">
                <input type="hidden" name="reservation_id" value="<?= $resId ?>">
                <input type="hidden" name="action" value="checkin">
                <button type="submit" class="btn-success">Perform Check-In</button>
            </form>
        <?php endif; ?>
        <?php if (in_array(current_role(), ['admin', 'receptionist'], true) && $res['status'] === 'checked_in'): ?>
            <form method="post">
                <input type="hidden" name="reservation_id" value="<?= $resId ?>">
                <input type="hidden" name="action" value="checkout">
                <button type="submit" class="btn-success">Perform Check-Out</button>
            </form>
        <?php endif; ?>
        <?php if ($res['status'] === 'confirmed'): ?>
            <form method="post">
                <input type="hidden" name="reservation_id" value="<?= $resId ?>">
                <input type="hidden" name="action" value="cancel">
                <button type="submit" class="btn-danger">Cancel Reservation</button>
            </form>
        <?php endif; ?>
    </div>
</div>

<div class="grid-2">
    <div class="card">
        <h3>Ordered Extra Services (<code>sp_order_service</code>)</h3>
        <?php if (in_array($res['status'], ['confirmed', 'checked_in'], true)): ?>
        <form method="post" class="form-row">
            <input type="hidden" name="reservation_id" value="<?= $resId ?>">
            <input type="hidden" name="action" value="order_service">
            <div class="form-group">
                <label>Service</label>
                <select name="service_id" required>
                    <?php foreach ($hotelServices as $sv): ?>
                        <option value="<?= (int)$sv['service_id'] ?>"><?= h($sv['service_name']) ?> ($<?= number_format((float)$sv['price'], 2) ?>)</option>
                    <?php endforeach; ?>
                </select>
            </div>
            <div class="form-group" style="max-width:90px;">
                <label>Qty</label>
                <input type="number" name="quantity" value="1" min="1" max="20">
            </div>
            <div class="form-group" style="max-width:150px;">
                <label>Date</label>
                <input type="date" name="order_date" value="<?= h($res['check_in']) ?>">
            </div>
            <div><button type="submit" class="btn-sm">Add Service</button></div>
        </form>
        <?php endif; ?>
        <table>
            <thead><tr><th>Service</th><th>Unit Price</th><th>Qty</th><th>Line Total</th><th>Date</th></tr></thead>
            <tbody>
                <?php if (empty($servicesOrdered)): ?>
                    <tr><td colspan="5">No extra services ordered yet.</td></tr>
                <?php else: foreach ($servicesOrdered as $so): ?>
                    <tr>
                        <td><?= h($so['service_name']) ?></td>
                        <td>$<?= number_format((float)$so['price'], 2) ?></td>
                        <td><?= (int)$so['quantity'] ?></td>
                        <td><strong>$<?= number_format((float)$so['line_total'], 2) ?></strong></td>
                        <td><?= h($so['order_date']) ?></td>
                    </tr>
                <?php endforeach; endif; ?>
            </tbody>
        </table>
    </div>

    <div class="card">
        <h3>Payments (<code>sp_record_payment</code>)</h3>
        <?php if (in_array(current_role(), ['admin', 'receptionist'], true) && (float)$res['remaining_balance'] > 0 && $res['status'] !== 'cancelled'): ?>
        <form method="post" class="form-row">
            <input type="hidden" name="reservation_id" value="<?= $resId ?>">
            <input type="hidden" name="action" value="record_payment">
            <div class="form-group" style="max-width:120px;">
                <label>Amount ($)</label>
                <input type="number" step="0.01" name="amount" value="<?= number_format((float)$res['remaining_balance'], 2, '.', '') ?>" required>
            </div>
            <div class="form-group">
                <label>Method</label>
                <select name="method">
                    <option value="credit_card">Credit Card</option>
                    <option value="debit_card">Debit Card</option>
                    <option value="cash">Cash</option>
                    <option value="bank_transfer">Bank Transfer</option>
                </select>
            </div>
            <div class="form-group" style="max-width:150px;">
                <label>Date</label>
                <input type="date" name="payment_date" value="<?= date('Y-m-d') ?>">
            </div>
            <div><button type="submit" class="btn-success btn-sm">Record Payment</button></div>
        </form>
        <?php endif; ?>
        <table>
            <thead><tr><th>ID</th><th>Amount</th><th>Method</th><th>Date</th></tr></thead>
            <tbody>
                <?php if (empty($payments)): ?>
                    <tr><td colspan="4">No payments recorded yet.</td></tr>
                <?php else: foreach ($payments as $p): ?>
                    <tr>
                        <td>#<?= (int)$p['payment_id'] ?></td>
                        <td><strong>$<?= number_format((float)$p['amount'], 2) ?></strong></td>
                        <td><?= h($p['method']) ?></td>
                        <td><?= h($p['payment_date']) ?></td>
                    </tr>
                <?php endforeach; endif; ?>
            </tbody>
        </table>
    </div>
</div>

<?php if ($res['status'] === 'completed'): ?>
<div class="card">
    <h3>Submit Stay Review (<code>sp_submit_review</code> &mdash; Enforced 1-1 &amp; Completed Only)</h3>
    <form method="post" class="form-row">
        <input type="hidden" name="reservation_id" value="<?= $resId ?>">
        <input type="hidden" name="action" value="submit_review">
        <div class="form-group" style="max-width:120px;">
            <label>Rating (1-5)</label>
            <select name="rating">
                <option value="5">5 - Excellent</option>
                <option value="4">4 - Very Good</option>
                <option value="3">3 - Good</option>
                <option value="2">2 - Fair</option>
                <option value="1">1 - Poor</option>
            </select>
        </div>
        <div class="form-group">
            <label>Comment</label>
            <input type="text" name="comment" maxlength="500" placeholder="Share your stay experience...">
        </div>
        <div class="form-group" style="max-width:150px;">
            <label>Review Date</label>
            <input type="date" name="review_date" value="<?= date('Y-m-d') ?>">
        </div>
        <div><button type="submit">Submit Review</button></div>
    </form>
</div>
<?php endif; ?>
<?php require_once __DIR__ . '/../includes/footer.php'; ?>
