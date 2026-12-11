<?php
/**
 * CSE 301 Database Management - Fall 2026 - Group02
 * Hotel Chain Reservation System - Guest Reviews Page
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

$hotels  = call_sp('sp_list_hotels', ['', 100, 0]);
$hotelId = (int)($_GET['hotel_id'] ?? 0);
$page    = max(1, (int)($_GET['page'] ?? 1));
$limit   = 20;
$offset  = ($page - 1) * $limit;

$reviews = call_sp('sp_get_hotel_reviews', [$hotelId, $limit, $offset]);
$pageTitle = 'Hotel Reviews';
require_once __DIR__ . '/../includes/header.php';
?>
<div class="card">
    <h2>Guest Reviews (<code>sp_get_hotel_reviews</code> &mdash; 6-Table JOIN)</h2>
    <form method="get" class="form-row">
        <div class="form-group">
            <label>Filter by Hotel</label>
            <select name="hotel_id">
                <option value="0">-- All Hotels --</option>
                <?php foreach ($hotels as $ht): ?>
                    <option value="<?= (int)$ht['hotel_id'] ?>" <?= $hotelId === (int)$ht['hotel_id'] ? 'selected' : '' ?>>
                        <?= h($ht['name']) ?> (<?= h($ht['city']) ?>)
                    </option>
                <?php endforeach; ?>
            </select>
        </div>
        <div><button type="submit">Filter</button></div>
    </form>

    <table>
        <thead>
            <tr><th>ID</th><th>Hotel</th><th>Guest</th><th>Rating</th><th>Comment</th><th>Date</th></tr>
        </thead>
        <tbody>
            <?php foreach ($reviews as $rv): ?>
            <tr>
                <td>#<?= (int)$rv['review_id'] ?></td>
                <td><?= h($rv['hotel_name']) ?> <small>(<?= h($rv['city']) ?>)</small></td>
                <td><?= h($rv['guest_name']) ?></td>
                <td><strong><?= (int)$rv['rating'] ?>/5</strong> <?= str_repeat('★', (int)$rv['rating']) ?></td>
                <td><?= h($rv['comment'] ?: '—') ?></td>
                <td><?= h($rv['review_date']) ?></td>
            </tr>
            <?php endforeach; ?>
        </tbody>
    </table>
</div>
<?php require_once __DIR__ . '/../includes/footer.php'; ?>
