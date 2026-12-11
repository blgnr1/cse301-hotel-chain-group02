<?php
/**
 * CSE 301 Database Management - Fall 2026 - Group02
 * Hotel Chain Reservation System - Guest Registration
 * Members:
 *   Emre Ayan          - 230610049
 *   Duha Tutal         - 230610012
 *   Kerem Bilginer     - 230610014
 *   Emirhan Coban      - 230610001
 *   Kardelen Bayraktar - 230610053
 */
require_once __DIR__ . '/../includes/db.php';
require_once __DIR__ . '/../includes/auth.php';

$message = '';
$error = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $firstName   = trim($_POST['first_name'] ?? '');
    $lastName    = trim($_POST['last_name'] ?? '');
    $email       = trim($_POST['email'] ?? '');
    $phone       = trim($_POST['phone'] ?? '');
    $nationality = trim($_POST['nationality'] ?? '');
    $username    = trim($_POST['username'] ?? '');
    $password    = $_POST['password'] ?? '';

    if ($firstName && $lastName && $email && $phone && $nationality && $username && strlen($password) >= 6) {
        try {
            $hash = password_hash($password, PASSWORD_BCRYPT);
            $res = call_sp('sp_register_guest', [$firstName, $lastName, $email, $phone, $nationality, $username, $hash]);
            $newId = $res[0]['guest_id'] ?? '';
            $message = "Guest account created successfully (Guest ID: {$newId}). You can now log in.";
        } catch (PDOException $e) {
            $error = 'Registration failed: ' . $e->getMessage();
        }
    } else {
        $error = 'Please fill in all fields (password must be at least 6 characters).';
    }
}

$pageTitle = 'Guest Registration';
require_once __DIR__ . '/../includes/header.php';
?>
<div class="card" style="max-width:640px;margin:0 auto;">
    <h2>Register New Guest Account</h2>
    <?php if ($message): ?><div class="alert alert-success"><?= h($message) ?></div><?php endif; ?>
    <?php if ($error): ?><div class="alert alert-error"><?= h($error) ?></div><?php endif; ?>
    <form method="post">
        <div class="form-row">
            <div class="form-group"><label>First Name</label><input name="first_name" required></div>
            <div class="form-group"><label>Last Name</label><input name="last_name" required></div>
        </div>
        <div class="form-row">
            <div class="form-group"><label>Email</label><input type="email" name="email" required></div>
            <div class="form-group"><label>Phone</label><input name="phone" required placeholder="+90 555 000 0000"></div>
        </div>
        <div class="form-row">
            <div class="form-group"><label>Nationality</label><input name="nationality" required value="Turkey"></div>
            <div class="form-group"><label>Username</label><input name="username" required></div>
        </div>
        <div class="form-group" style="margin-bottom:14px;">
            <label>Password (min 6 chars)</label>
            <input type="password" name="password" required minlength="6">
        </div>
        <button type="submit">Register</button>
        <a class="btn btn-secondary" href="/login.php" style="margin-left:8px;">Back to Login</a>
    </form>
</div>
<?php require_once __DIR__ . '/../includes/footer.php'; ?>
