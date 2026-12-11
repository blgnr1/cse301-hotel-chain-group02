<?php
/**
 * CSE 301 Database Management - Fall 2026 - Group02
 * Hotel Chain Reservation System - Role-Based Dashboard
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

$hotels = call_sp('sp_list_hotels', ['', 10, 0]);
$pageTitle = 'Dashboard';
require_once __DIR__ . '/../includes/header.php';
?>
<div class="card">
    <h1>Welcome, <?= h($_SESSION['full_name']) ?></h1>
    <p>
        Logged in as <strong><?= h(strtoupper($_SESSION['role'])) ?></strong>
        <?php if (!empty($_SESSION['hotel_name'])): ?>
            &mdash; Assigned Hotel: <strong><?= h($_SESSION['hotel_name']) ?></strong> (<?= h($_SESSION['dept_name']) ?>)
        <?php endif; ?>
    </p>
    <div class="grid-3">
        <div class="stat-box">
            <div class="stat-label">Session Role</div>
            <div class="stat-value"><?= h(ucfirst($_SESSION['role'])) ?></div>
        </div>
        <div class="stat-box">
            <div class="stat-label">Session Page Views</div>
            <div class="stat-value"><?= (int)$_SESSION['page_views'] ?></div>
        </div>
        <div class="stat-box">
            <div class="stat-label">Last Activity</div>
            <div class="stat-value" style="font-size:1.05rem;"><?= h($_SESSION['last_activity']) ?></div>
        </div>
    </div>
</div>

<div class="card">
    <h2>Quick Actions</h2>
    <div style="display:flex;gap:12px;flex-wrap:wrap;">
        <a class="btn" href="/rooms.php">Search &amp; Book Rooms</a>
        <a class="btn btn-secondary" href="/reservations.php"><?= current_role() === 'guest' ? 'My Reservations' : 'Manage Reservations' ?></a>
        <a class="btn btn-secondary" href="/reviews.php">Guest Reviews</a>
        <?php if (current_role() === 'admin'): ?>
            <a class="btn btn-success" href="/admin_reports.php">Admin Reports &amp; Hotel Management</a>
        <?php endif; ?>
    </div>
</div>

<div class="card">
    <h2>Top Hotels in the Chain (Paginated via <code>sp_list_hotels</code>)</h2>
    <table>
        <thead>
            <tr><th>ID</th><th>Hotel Name</th><th>City</th><th>Stars</th><th>Phone</th></tr>
        </thead>
        <tbody>
            <?php foreach ($hotels as $ht): ?>
            <tr>
                <td><?= (int)$ht['hotel_id'] ?></td>
                <td><?= h($ht['name']) ?></td>
                <td><?= h($ht['city']) ?></td>
                <td><?= str_repeat('★', (int)$ht['star_rating']) ?> (<?= (int)$ht['star_rating'] ?>)</td>
                <td><?= h($ht['phone']) ?></td>
            </tr>
            <?php endforeach; ?>
        </tbody>
    </table>
</div>
<?php require_once __DIR__ . '/../includes/footer.php'; ?>
