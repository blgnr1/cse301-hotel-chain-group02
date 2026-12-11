<?php
/**
 * CSE 301 Database Management - Fall 2026 - Group02
 * Hotel Chain Reservation System - Session, Activity Tracking & Role-Based Access Control
 * Members:
 *   Emre Ayan          - 230610049
 *   Duha Tutal         - 230610012
 *   Kerem Bilginer     - 230610014
 *   Emirhan Coban      - 230610001
 *   Kardelen Bayraktar - 230610053
 */

if (session_status() === PHP_SESSION_NONE) {
    session_start();
}

function is_logged_in(): bool {
    return isset($_SESSION['user_id'], $_SESSION['role']);
}

function current_role(): ?string {
    return $_SESSION['role'] ?? null;
}

function track_activity(string $pageName): void {
    if (is_logged_in()) {
        $_SESSION['last_activity'] = date('Y-m-d H:i:s');
        $_SESSION['last_page'] = $pageName;
        $_SESSION['page_views'] = ($_SESSION['page_views'] ?? 0) + 1;
    }
}

function require_login(): void {
    if (!is_logged_in()) {
        header('Location: /login.php');
        exit;
    }
}

function require_role(array $allowedRoles): void {
    require_login();
    if (!in_array($_SESSION['role'], $allowedRoles, true)) {
        http_response_code(403);
        echo '<h2>403 Forbidden</h2><p>Your role (' . htmlspecialchars($_SESSION['role']) . ') is not authorized to access this page.</p><p><a href="/index.php">Return to Dashboard</a></p>';
        exit;
    }
}

function h(?string $str): string {
    return htmlspecialchars((string)$str, ENT_QUOTES, 'UTF-8');
}
