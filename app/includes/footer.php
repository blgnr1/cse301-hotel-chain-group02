<?php
/**
 * CSE 301 Database Management - Fall 2026 - Group02
 * Hotel Chain Reservation System - Shared Footer
 * Members:
 *   Emre Ayan          - 230610049
 *   Duha Tutal         - 230610012
 *   Kerem Bilginer     - 230610014
 *   Emirhan Coban      - 230610001
 *   Kardelen Bayraktar - 230610053
 */
?>
</main>
<footer class="footer">
    <div class="container">
        CSE 301 Database Management (Fall 2026) &mdash; Group02 Hotel Chain Reservation System
        <?php if (is_logged_in()): ?>
            | Session Active Since: <?= h($_SESSION['login_time'] ?? '') ?>
            | Last Activity: <?= h($_SESSION['last_activity'] ?? '') ?>
        <?php endif; ?>
    </div>
</footer>
</body>
</html>
