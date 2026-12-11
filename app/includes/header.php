<?php
/**
 * CSE 301 Database Management - Fall 2026 - Group02
 * Hotel Chain Reservation System - Shared Header & Navigation
 * Members:
 *   Emre Ayan          - 230610049
 *   Duha Tutal         - 230610012
 *   Kerem Bilginer     - 230610014
 *   Emirhan Coban      - 230610001
 *   Kardelen Bayraktar - 230610053
 */
require_once __DIR__ . '/auth.php';
$pageTitle = $pageTitle ?? 'Hotel Chain Reservation System';
track_activity($pageTitle);
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title><?= h($pageTitle) ?> | Group02 Hotel Chain</title>
    <link rel="stylesheet" href="/style.css">
</head>
<body>
<header class="topbar">
    <div class="container topbar-inner">
        <a class="brand" href="/index.php">Hotel Chain DB <span class="badge-group">Group02</span></a>
        <nav class="nav">
            <?php if (is_logged_in()): ?>
                <a href="/index.php">Dashboard</a>
                <a href="/rooms.php">Search Rooms</a>
                <a href="/reservations.php"><?= current_role() === 'guest' ? 'My Reservations' : 'Reservations' ?></a>
                <a href="/reviews.php">Reviews</a>
                <?php if (current_role() === 'admin'): ?>
                    <a href="/admin_reports.php">Admin &amp; Reports</a>
                <?php endif; ?>
                <span class="user-pill">
                    <?= h($_SESSION['full_name']) ?> (<strong><?= h(strtoupper($_SESSION['role'])) ?></strong>)
                    &middot; Views: <?= (int)($_SESSION['page_views'] ?? 1) ?>
                </span>
                <a class="btn-logout" href="/logout.php">Logout</a>
            <?php else: ?>
                <a href="/login.php">Login</a>
                <a href="/register.php">Guest Register</a>
            <?php endif; ?>
        </nav>
    </div>
</header>
<main class="container main-content">
