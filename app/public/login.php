<?php
/**
 * CSE 301 Database Management - Fall 2026 - Group02
 * Hotel Chain Reservation System - Login Page (Staff & Guest)
 * Members:
 *   Emre Ayan          - 230610049
 *   Duha Tutal         - 230610012
 *   Kerem Bilginer     - 230610014
 *   Emirhan Coban      - 230610001
 *   Kardelen Bayraktar - 230610053
 */
require_once __DIR__ . '/../includes/db.php';
require_once __DIR__ . '/../includes/auth.php';

if (is_logged_in()) {
    header('Location: /index.php');
    exit;
}

$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $accountType = $_POST['account_type'] ?? 'guest';
    $username = trim($_POST['username'] ?? '');
    $password = $_POST['password'] ?? '';

    try {
        if ($accountType === 'staff') {
            $rows = call_sp('sp_login_staff', [$username]);
            if (!empty($rows) && password_verify($password, $rows[0]['password_hash'])) {
                session_regenerate_id(true);
                $_SESSION['user_id']       = (int)$rows[0]['staff_id'];
                $_SESSION['role']          = $rows[0]['role']; // 'admin' or 'receptionist'
                $_SESSION['username']      = $rows[0]['username'];
                $_SESSION['full_name']     = $rows[0]['first_name'] . ' ' . $rows[0]['last_name'];
                $_SESSION['hotel_id']      = (int)$rows[0]['hotel_id'];
                $_SESSION['hotel_name']    = $rows[0]['hotel_name'];
                $_SESSION['dept_name']     = $rows[0]['dept_name'];
                $_SESSION['login_time']    = date('Y-m-d H:i:s');
                $_SESSION['last_activity'] = date('Y-m-d H:i:s');
                $_SESSION['page_views']    = 0;
                header('Location: /index.php');
                exit;
            }
        } else {
            $rows = call_sp('sp_login_guest', [$username]);
            if (!empty($rows) && password_verify($password, $rows[0]['password_hash'])) {
                session_regenerate_id(true);
                $_SESSION['user_id']       = (int)$rows[0]['guest_id'];
                $_SESSION['role']          = 'guest';
                $_SESSION['username']      = $rows[0]['username'];
                $_SESSION['full_name']     = $rows[0]['first_name'] . ' ' . $rows[0]['last_name'];
                $_SESSION['email']         = $rows[0]['email'];
                $_SESSION['login_time']    = date('Y-m-d H:i:s');
                $_SESSION['last_activity'] = date('Y-m-d H:i:s');
                $_SESSION['page_views']    = 0;
                header('Location: /index.php');
                exit;
            }
        }
        $error = 'Invalid username or password.';
    } catch (PDOException $e) {
        $error = 'Login error: ' . $e->getMessage();
    }
}

$pageTitle = 'Login';
require_once __DIR__ . '/../includes/header.php';
?>
<div class="grid-2">
    <div class="card">
        <h2>Sign In to Hotel Chain System</h2>
        <?php if ($error): ?>
            <div class="alert alert-error"><?= h($error) ?></div>
        <?php endif; ?>
        <form method="post">
            <div class="form-group" style="margin-bottom:12px;">
                <label for="account_type">Account Type</label>
                <select id="account_type" name="account_type">
                    <option value="guest">Guest</option>
                    <option value="staff">Staff (Admin / Receptionist)</option>
                </select>
            </div>
            <div class="form-group" style="margin-bottom:12px;">
                <label for="username">Username</label>
                <input id="username" name="username" type="text" required placeholder="e.g. mehmetkorkmaz1 or anna.simsek4">
            </div>
            <div class="form-group" style="margin-bottom:16px;">
                <label for="password">Password</label>
                <input id="password" name="password" type="password" required placeholder="Demo@2026">
            </div>
            <button type="submit">Login</button>
            <a class="btn btn-secondary" href="/register.php" style="margin-left:8px;">Register as Guest</a>
        </form>
    </div>
    <div class="card">
        <h3>Demo Accounts (Password: <code>Demo@2026</code>)</h3>
        <p>All sample accounts in <code>hotel_chain_db</code> use bcrypt-hashed passwords.</p>
        <table>
            <thead>
                <tr><th>Role</th><th>Account Type</th><th>Sample Username</th></tr>
            </thead>
            <tbody>
                <tr><td><strong>Admin</strong></td><td>Staff</td><td><code>anna.simsek4</code></td></tr>
                <tr><td><strong>Receptionist</strong></td><td>Staff</td><td><code>emma.brown1</code></td></tr>
                <tr><td><strong>Guest</strong></td><td>Guest</td><td><code>mehmetkorkmaz1</code></td></tr>
            </tbody>
        </table>
    </div>
</div>
<?php require_once __DIR__ . '/../includes/footer.php'; ?>
