<?php
/**
 * CSE 301 Database Management - Fall 2026 - Group02
 * Hotel Chain Reservation System - Reservations List (Guest & Staff)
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

$page   = max(1, (int)($_GET['page'] ?? 1));
$limit  = 20;
$offset = ($page - 1) * $limit;

if (current_role() === 'guest') {
    $reservations = call_sp('sp_get_guest_reservations', [(int)$_SESSION['user_id'], $limit, $offset]);
    $pageTitle = 'My Reservations';
} else {
    $status  = $_GET['status'] ?? '';
    $hotelId = (int)($_GET['hotel_id'] ?? 0);
    $hotels  = call_sp('sp_list_hotels', ['', 100, 0]);
    $reservations = call_sp('sp_get_all_reservations', [$status, $hotelId, $limit, $offset]);
    $pageTitle = 'Manage Reservations';
}

require_once __DIR__ . '/../includes/header.php';
?>
<div class="card">
    <h2><?= h($pageTitle) ?></h2>
    <?php if (current_role() !== 'guest'): ?>
    <form method="get" class="form-row">
        <div class="form-group">
            <label>Status Filter</label>
            <select name="status">
                <option value="">-- All Statuses --</option>
                <?php foreach (['confirmed', 'checked_in', 'completed', 'cancelled'] as $st): ?>
                    <option value="<?= $st ?>" <?= ($status ?? '') === $st ? 'selected' : '' ?>><?= ucfirst(str_replace('_', ' ', $st)) ?></option>
                <?php endforeach; ?>
            </select>
        </div>
        <div class="form-group">
            <label>Hotel Filter</label>
            <select name="hotel_id">
                <option value="0">-- All Hotels --</option>
                <?php foreach ($hotels as $ht): ?>
                    <option value="<?= (int)$ht['hotel_id'] ?>" <?= ($hotelId ?? 0) === (int)$ht['hotel_id'] ? 'selected' : '' ?>>
                        <?= h($ht['name']) ?> (<?= h($ht['city']) ?>)
                    </option>
                <?php endforeach; ?>
            </select>
        </div>
        <div><button type="submit">Filter</button></div>
    </form>
    <?php endif; ?>

    <table>
        <thead>
            <tr>
                <th>ID</th>
                <?php if (current_role() !== 'guest'): ?><th>Guest</th><?php endif; ?>
                <th>Hotel</th>
                <th>Rooms</th>
                <th>Dates</th>
                <th>Status</th>
                <th>Total / Paid / Balance</th>
                <th>Action</th>
            </tr>
        </thead>
        <tbody>
            <?php foreach ($reservations as $res): ?>
            <tr>
                <td><strong>#<?= (int)$res['reservation_id'] ?></strong></td>
                <?php if (current_role() !== 'guest'): ?>
                    <td><?= h($res['guest_name']) ?><br><small><?= h($res['guest_email']) ?></small></td>
                <?php endif; ?>
                <td><?= h($res['hotel_name']) ?></td>
                <td><?= h($res['rooms'] ?? $res['room_numbers']) ?></td>
                <td><?= h($res['check_in']) ?> &rarr; <?= h($res['check_out']) ?></td>
                <td><span class="status-pill status-<?= h($res['status']) ?>"><?= h($res['status']) ?></span></td>
                <td>
                    $<?= number_format((float)$res['total_amount'], 2) ?> /
                    $<?= number_format((float)$res['paid_amount'], 2) ?> /
                    <strong>$<?= number_format((float)$res['remaining_balance'], 2) ?></strong>
                </td>
                <td>
                    <a class="btn btn-sm" href="/reservation_detail.php?id=<?= (int)$res['reservation_id'] ?>">Details</a>
                </td>
            </tr>
            <?php endforeach; ?>
        </tbody>
    </table>

    <div class="pagination">
        <?php if ($page > 1): ?>
            <a class="btn btn-secondary btn-sm" href="?page=<?= $page - 1 ?>&status=<?= urlencode($status ?? '') ?>&hotel_id=<?= (int)($hotelId ?? 0) ?>">&laquo; Previous</a>
        <?php endif; ?>
        <span>Page <?= $page ?></span>
        <?php if (count($reservations) === $limit): ?>
            <a class="btn btn-secondary btn-sm" href="?page=<?= $page + 1 ?>&status=<?= urlencode($status ?? '') ?>&hotel_id=<?= (int)($hotelId ?? 0) ?>">Next &raquo;</a>
        <?php endif; ?>
    </div>
</div>
<?php require_once __DIR__ . '/../includes/footer.php'; ?>
