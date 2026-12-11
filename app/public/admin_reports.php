<?php
/**
 * CSE 301 Database Management - Fall 2026 - Group02
 * Hotel Chain Reservation System - Admin Analytics (Complex JOIN + GROUP BY) & Hotel/Service Management
 * Members:
 *   Emre Ayan          - 230610049
 *   Duha Tutal         - 230610012
 *   Kerem Bilginer     - 230610014
 *   Emirhan Coban      - 230610001
 *   Kardelen Bayraktar - 230610053
 */
require_once __DIR__ . '/../includes/db.php';
require_once __DIR__ . '/../includes/auth.php';
require_role(['admin']);

$message = '';
$error = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $action = $_POST['action'] ?? '';
    try {
        if ($action === 'add_hotel') {
            $out = call_sp('sp_admin_add_hotel', [
                trim($_POST['name']),
                trim($_POST['city']),
                trim($_POST['address']),
                trim($_POST['phone']),
                (int)$_POST['star_rating']
            ]);
            $message = 'New hotel added with Hotel ID #' . ($out[0]['hotel_id'] ?? '');
        } elseif ($action === 'add_service') {
            $out = call_sp('sp_admin_add_service', [
                (int)$_POST['hotel_id'],
                trim($_POST['service_name']),
                (float)$_POST['price']
            ]);
            $message = 'New service added with Service ID #' . ($out[0]['service_id'] ?? '');
        }
    } catch (PDOException $e) {
        $error = 'Admin operation failed: ' . $e->getMessage();
    }
}

$minStar = (int)($_GET['min_star'] ?? 1);
$report  = call_sp('sp_report_hotel_performance', [$minStar, 15, 0]);
$hotels  = call_sp('sp_list_hotels', ['', 100, 0]);

$pageTitle = 'Admin Reports & Management';
require_once __DIR__ . '/../includes/header.php';
?>
<div class="card">
    <h2>Hotel Performance &amp; Revenue Report (<code>sp_report_hotel_performance</code>)</h2>
    <p>Complex 6-table <code>JOIN</code> + <code>GROUP BY</code> + <code>HAVING</code> analytical query computing occupancy, active reservations, billed &amp; collected revenue, and average guest ratings directly in the database.</p>
    <?php if ($message): ?><div class="alert alert-success"><?= h($message) ?></div><?php endif; ?>
    <?php if ($error): ?><div class="alert alert-error"><?= h($error) ?></div><?php endif; ?>

    <form method="get" class="form-row">
        <div class="form-group" style="max-width:200px;">
            <label>Minimum Star Rating</label>
            <select name="min_star">
                <?php for ($s = 1; $s <= 5; $s++): ?>
                    <option value="<?= $s ?>" <?= $minStar === $s ? 'selected' : '' ?>><?= $s ?>+ Stars</option>
                <?php endfor; ?>
            </select>
        </div>
        <div><button type="submit">Run Report</button></div>
    </form>

    <table>
        <thead>
            <tr>
                <th>Hotel</th>
                <th>City</th>
                <th>Stars</th>
                <th>Rooms (Occ.)</th>
                <th>Occupancy %</th>
                <th>Active Res.</th>
                <th>Billed Rev.</th>
                <th>Collected Rev.</th>
                <th>Avg Rating</th>
            </tr>
        </thead>
        <tbody>
            <?php foreach ($report as $row): ?>
            <tr>
                <td><strong><?= h($row['hotel_name']) ?></strong></td>
                <td><?= h($row['city']) ?></td>
                <td><?= (int)$row['star_rating'] ?>★</td>
                <td><?= (int)$row['total_rooms'] ?> (<?= (int)$row['occupied_rooms'] ?>)</td>
                <td><?= number_format((float)$row['occupancy_pct'], 1) ?>%</td>
                <td><?= (int)$row['active_reservations'] ?></td>
                <td>$<?= number_format((float)$row['billed_revenue'], 2) ?></td>
                <td><strong>$<?= number_format((float)$row['collected_revenue'], 2) ?></strong></td>
                <td><?= number_format((float)$row['avg_rating'], 2) ?> (<?= (int)$row['review_count'] ?>)</td>
            </tr>
            <?php endforeach; ?>
        </tbody>
    </table>
</div>

<div class="grid-2">
    <div class="card">
        <h3>Add New Hotel (<code>sp_admin_add_hotel</code>)</h3>
        <form method="post">
            <input type="hidden" name="action" value="add_hotel">
            <div class="form-group" style="margin-bottom:8px;"><label>Hotel Name</label><input name="name" required></div>
            <div class="form-row">
                <div class="form-group"><label>City</label><input name="city" required></div>
                <div class="form-group"><label>Stars (1-5)</label><input type="number" name="star_rating" min="1" max="5" value="5" required></div>
            </div>
            <div class="form-group" style="margin-bottom:8px;"><label>Address</label><input name="address" required></div>
            <div class="form-group" style="margin-bottom:12px;"><label>Phone</label><input name="phone" required></div>
            <button type="submit" class="btn-success">Add Hotel</button>
        </form>
    </div>

    <div class="card">
        <h3>Add Paid Service to Hotel (<code>sp_admin_add_service</code>)</h3>
        <form method="post">
            <input type="hidden" name="action" value="add_service">
            <div class="form-group" style="margin-bottom:8px;">
                <label>Hotel</label>
                <select name="hotel_id" required>
                    <?php foreach ($hotels as $ht): ?>
                        <option value="<?= (int)$ht['hotel_id'] ?>"><?= h($ht['name']) ?> (<?= h($ht['city']) ?>)</option>
                    <?php endforeach; ?>
                </select>
            </div>
            <div class="form-group" style="margin-bottom:8px;"><label>Service Name</label><input name="service_name" required placeholder="e.g. VIP Airport Transfer"></div>
            <div class="form-group" style="margin-bottom:12px;"><label>Price ($)</label><input type="number" step="0.01" min="0" name="price" required value="75.00"></div>
            <button type="submit" class="btn-success">Add Service</button>
        </form>
    </div>
</div>
<?php require_once __DIR__ . '/../includes/footer.php'; ?>
