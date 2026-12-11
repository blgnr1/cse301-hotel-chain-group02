<?php
/**
 * CSE 301 Database Management - Fall 2026 - Group02
 * Hotel Chain Reservation System - Database Connection & Stored Procedure Helper
 * Members:
 *   Emre Ayan          - 230610049
 *   Duha Tutal         - 230610012
 *   Kerem Bilginer     - 230610014
 *   Emirhan Coban      - 230610001
 *   Kardelen Bayraktar - 230610053
 */

function get_db(): PDO {
    static $pdo = null;
    if ($pdo === null) {
        $host = getenv('DB_HOST') ?: '127.0.0.1';
        $port = getenv('DB_PORT') ?: '3306';
        $name = getenv('DB_NAME') ?: 'hotel_chain_db';
        $user = getenv('DB_USER') ?: 'root';
        $pass = getenv('DB_PASS') !== false ? getenv('DB_PASS') : '';

        $dsn = "mysql:host={$host};port={$port};dbname={$name};charset=utf8mb4";
        $pdo = new PDO($dsn, $user, $pass, [
            PDO::ATTR_ERRMODE            => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            PDO::ATTR_EMULATE_PREPARES   => false,
        ]);
    }
    return $pdo;
}

/**
 * Execute a stored procedure and return all rows from the first result set.
 * Properly closes cursor so subsequent CALL statements succeed on the same connection.
 */
function call_sp(string $procName, array $params = []): array {
    $pdo = get_db();
    $placeholders = implode(', ', array_fill(0, count($params), '?'));
    $stmt = $pdo->prepare("CALL {$procName}({$placeholders})");
    $stmt->execute(array_values($params));
    $rows = $stmt->fetchAll();
    while ($stmt->nextRowset()) {
        // drain any additional result sets
    }
    $stmt->closeCursor();
    return $rows;
}
