# CSE 301 Database Management (Fall 2026) — Project Part 2
## Group02: Hotel Chain Reservation System

### Group Members
- Emre Ayan (230610049)
- Duha Tutal (230610012)
- Kerem Bilginer (230610014)
- Emirhan Coban (230610001)
- Kardelen Bayraktar (230610053)

### Quick Start (Docker Compose)
1. Ensure Docker Desktop is running.
2. From this directory, run:
   ```bash
   docker compose up -d --build
   ```
3. Open `http://localhost:8085/login.php` in your browser.
4. Demo credentials (password for all sample accounts: `Demo@2026`):
   - **Admin:** `anna.simsek4` (Account Type: Staff)
   - **Receptionist:** `emma.brown1` (Account Type: Staff)
   - **Guest:** `mehmetkorkmaz1` (Account Type: Guest)

### Database Files
- `sql/01_Group02_Part1_HotelChainDB.sql`: Schema (14 tables, constraints) and sample data (100+ rows/table).
- `sql/02_Group02_Part2_Procedures_Triggers.sql`: 5 Triggers and 22 Stored Procedures (including 9 multi-table JOIN queries and 1 complex 6-table JOIN + GROUP BY analytics procedure).
