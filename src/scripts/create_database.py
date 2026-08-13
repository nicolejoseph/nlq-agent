import calendar
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path


RANDOM_SEED = 42

NBA_OPPONENTS = [
    "New York Knicks",
    "Boston Celtics",
    "Miami Heat",
    "Philadelphia 76ers",
    "Chicago Bulls",
    "Los Angeles Lakers",
    "Milwaukee Bucks",
    "Cleveland Cavaliers",
]

WNBA_OPPONENTS = [
    "Chicago Sky",
    "Las Vegas Aces",
    "Connecticut Sun",
    "Seattle Storm",
    "Indiana Fever",
    "Minnesota Lynx",
    "Phoenix Mercury",
    "Atlanta Dream",
]

COLLEGE_MATCHUPS = [
    ("St. John's Red Storm", "Villanova Wildcats"),
    ("Seton Hall Pirates", "Providence Friars"),
    ("Rutgers Scarlet Knights", "Maryland Terrapins"),
    ("Fordham Rams", "VCU Rams"),
]

HOCKEY_MATCHUPS = [
    (
        "New York Islanders",
        "New York Rangers",
        "UBS Arena",
    ),
    (
        "New York Islanders",
        "Boston Bruins",
        "UBS Arena",
    ),
    (
        "New Jersey Devils",
        "Philadelphia Flyers",
        "Prudential Center",
    ),
    (
        "New Jersey Devils",
        "Pittsburgh Penguins",
        "Prudential Center",
    ),
]

CONCERT_NAMES = [
    "Midnight Avenue Live",
    "Neon Skyline Tour",
    "City Lights World Tour",
    "Echo Harbor Live",
    "Golden Hour Sessions",
    "Northbound Arena Tour",
    "Electric Bloom Tour",
    "Afterglow Nights",
]

COMEDY_NAMES = [
    "Laugh Lines Live",
    "The Weekend Stand-Up Show",
    "No Filter Comedy Tour",
    "Late Night Stories",
    "Crowd Work Live",
    "The Punchline Tour",
]

FAMILY_NAMES = [
    "Adventure on Ice",
    "Superhero Spectacular",
    "Dino Discovery Live",
    "Circus of Wonders",
    "Magic Kingdom Live",
    "Family Fun Festival",
]

WRESTLING_NAMES = [
    "Championship Wrestling Live",
    "Saturday Night Wrestling",
    "Arena Wrestling Showcase",
    "Battle for the Belt",
    "Wrestling Supercard",
]

ESPORTS_NAMES = [
    "Metro Esports Championship",
    "Pro Gaming Arena",
    "Champions Gaming Series",
    "East Coast Esports Invitational",
    "Arena Gaming Finals",
]


def create_tables(conn):
    conn.executescript(
        """
        CREATE TABLE venues (
            venue_id INTEGER PRIMARY KEY,
            venue_name TEXT NOT NULL UNIQUE,
            city TEXT NOT NULL,
            state TEXT NOT NULL,
            capacity INTEGER NOT NULL
        );

        CREATE TABLE events (
            event_id INTEGER PRIMARY KEY,
            event_name TEXT NOT NULL,
            event_date TEXT NOT NULL,
            venue_id INTEGER NOT NULL,
            event_category TEXT NOT NULL,
            league TEXT,
            home_team TEXT,
            away_team TEXT,
            FOREIGN KEY (venue_id) REFERENCES venues(venue_id)
        );

        CREATE TABLE ticket_sales (
            sale_id INTEGER PRIMARY KEY,
            event_id INTEGER NOT NULL,
            sale_date TEXT NOT NULL,
            quantity INTEGER NOT NULL CHECK (quantity > 0),
            unit_price REAL NOT NULL CHECK (unit_price > 0),
            FOREIGN KEY (event_id) REFERENCES events(event_id)
        );
        """
    )


def insert_venues(conn):
    venues = [
        (1, "Barclays Center", "Brooklyn", "NY", 19000),
        (2, "Madison Square Garden", "New York", "NY", 19800),
        (3, "UBS Arena", "Elmont", "NY", 17200),
        (4, "Prudential Center", "Newark", "NJ", 16500),
    ]

    conn.executemany(
        """
        INSERT INTO venues (
            venue_id,
            venue_name,
            city,
            state,
            capacity
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        venues,
    )

    return {
        venue_name: venue_id
        for venue_id, venue_name, *_ in venues
    }


def iter_months(start_year, start_month, end_year, end_month):
    year = start_year
    month = start_month

    while (year, month) <= (end_year, end_month):
        yield year, month

        month += 1

        if month == 13:
            month = 1
            year += 1


def random_date_in_month(year, month):
    last_day = calendar.monthrange(year, month)[1]
    day = random.randint(1, last_day)

    return date(year, month, day)


def make_event(
    event_id,
    name,
    event_date,
    venue_id,
    category,
    league=None,
    home_team=None,
    away_team=None,
):
    return (
        event_id,
        name,
        event_date.isoformat(),
        venue_id,
        category,
        league,
        home_team,
        away_team,
    )


def generate_events(conn, venue_ids):
    events = []
    event_id = 1
    month_index = 0

    all_venues = [
        venue_ids["Barclays Center"],
        venue_ids["Madison Square Garden"],
        venue_ids["UBS Arena"],
        venue_ids["Prudential Center"],
    ]

    special_categories = [
        "Hockey",
        "Wrestling",
        "Esports",
    ]

    for year, month in iter_months(2024, 1, 2026, 7):
        monthly_events = []

        # Nets games during typical NBA season months.
        if month in {1, 2, 3, 4, 10, 11, 12}:
            opponent = random.choice(NBA_OPPONENTS)

            monthly_events.append(
                (
                    f"Brooklyn Nets vs {opponent}",
                    random_date_in_month(year, month),
                    venue_ids["Barclays Center"],
                    "Basketball",
                    "NBA",
                    "Brooklyn Nets",
                    opponent,
                )
            )

        # Liberty games during typical WNBA season months.
        else:
            opponent = random.choice(WNBA_OPPONENTS)

            monthly_events.append(
                (
                    f"New York Liberty vs {opponent}",
                    random_date_in_month(year, month),
                    venue_ids["Barclays Center"],
                    "Basketball",
                    "WNBA",
                    "New York Liberty",
                    opponent,
                )
            )

        # Add another basketball event each month.
        if month in {5, 6, 7, 8, 9}:
            opponent = random.choice(WNBA_OPPONENTS)

            monthly_events.append(
                (
                    f"New York Liberty vs {opponent}",
                    random_date_in_month(year, month),
                    venue_ids["Barclays Center"],
                    "Basketball",
                    "WNBA",
                    "New York Liberty",
                    opponent,
                )
            )

        else:
            home_team, away_team = random.choice(
                COLLEGE_MATCHUPS
            )

            college_venue = random.choice(all_venues)

            monthly_events.append(
                (
                    f"{home_team} vs {away_team}",
                    random_date_in_month(year, month),
                    college_venue,
                    "Basketball",
                    "College",
                    home_team,
                    away_team,
                )
            )

        # Two concerts each month.
        monthly_events.append(
            (
                random.choice(CONCERT_NAMES),
                random_date_in_month(year, month),
                random.choice(all_venues),
                "Concert",
                None,
                None,
                None,
            )
        )

        monthly_events.append(
            (
                random.choice(CONCERT_NAMES),
                random_date_in_month(year, month),
                random.choice(all_venues),
                "Concert",
                None,
                None,
                None,
            )
        )

        # One comedy event each month.
        monthly_events.append(
            (
                random.choice(COMEDY_NAMES),
                random_date_in_month(year, month),
                random.choice(all_venues),
                "Comedy",
                None,
                None,
                None,
            )
        )

        # One family event each month.
        monthly_events.append(
            (
                random.choice(FAMILY_NAMES),
                random_date_in_month(year, month),
                random.choice(all_venues),
                "Family",
                None,
                None,
                None,
            )
        )

        # Add one rotating special category each month.
        # This ensures there are enough categories for
        # meaningful "top 5 categories" queries.
        special_category = special_categories[
            month_index % len(special_categories)
        ]

        if special_category == "Hockey":
            (
                home_team,
                away_team,
                venue_name,
            ) = random.choice(HOCKEY_MATCHUPS)

            monthly_events.append(
                (
                    f"{home_team} vs {away_team}",
                    random_date_in_month(year, month),
                    venue_ids[venue_name],
                    "Hockey",
                    "NHL",
                    home_team,
                    away_team,
                )
            )

        elif special_category == "Wrestling":
            special_venue = all_venues[
                month_index % len(all_venues)
            ]

            monthly_events.append(
                (
                    random.choice(WRESTLING_NAMES),
                    random_date_in_month(year, month),
                    special_venue,
                    "Wrestling",
                    None,
                    None,
                    None,
                )
            )

        else:
            special_venue = all_venues[
                month_index % len(all_venues)
            ]

            monthly_events.append(
                (
                    random.choice(ESPORTS_NAMES),
                    random_date_in_month(year, month),
                    special_venue,
                    "Esports",
                    None,
                    None,
                    None,
                )
            )

        for event in monthly_events:
            events.append(
                make_event(
                    event_id,
                    *event,
                )
            )

            event_id += 1

        month_index += 1

    conn.executemany(
        """
        INSERT INTO events (
            event_id,
            event_name,
            event_date,
            venue_id,
            event_category,
            league,
            home_team,
            away_team
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        events,
    )

    return events


def get_price_range(event_category, league):
    if event_category == "Basketball":
        if league == "NBA":
            return 90.0, 350.0

        if league == "WNBA":
            return 45.0, 180.0

        return 30.0, 120.0

    if event_category == "Concert":
        return 70.0, 300.0

    if event_category == "Comedy":
        return 40.0, 140.0

    if event_category == "Family":
        return 25.0, 90.0

    if event_category == "Hockey":
        return 60.0, 220.0

    if event_category == "Wrestling":
        return 55.0, 200.0

    if event_category == "Esports":
        return 35.0, 130.0

    return 25.0, 100.0


def split_ticket_quantity(total_quantity, row_count):
    """
    Split an event's total tickets sold across multiple
    ticket_sales rows while preserving the total quantity.
    """

    weights = [
        random.uniform(0.5, 1.5)
        for _ in range(row_count)
    ]

    total_weight = sum(weights)

    quantities = [
        max(
            1,
            int(total_quantity * weight / total_weight),
        )
        for weight in weights
    ]

    difference = total_quantity - sum(quantities)

    index = 0

    while difference > 0:
        quantities[index % row_count] += 1
        difference -= 1
        index += 1

    index = 0

    while difference < 0:
        current_index = index % row_count

        if quantities[current_index] > 1:
            quantities[current_index] -= 1
            difference += 1

        index += 1

    return quantities


def generate_ticket_sales(conn, events):
    venue_capacities = {
        venue_id: capacity
        for venue_id, capacity in conn.execute(
            """
            SELECT venue_id, capacity
            FROM venues
            """
        ).fetchall()
    }

    sales = []
    sale_id = 1

    for event in events:
        (
            event_id,
            _,
            event_date_text,
            venue_id,
            event_category,
            league,
            _,
            _,
        ) = event

        event_date = date.fromisoformat(event_date_text)

        capacity = venue_capacities[venue_id]

        # Each event sells roughly 55% to 92%
        # of the venue's capacity.
        target_tickets = random.randint(
            int(capacity * 0.55),
            int(capacity * 0.92),
        )

        row_count = random.randint(35, 55)

        quantities = split_ticket_quantity(
            target_tickets,
            row_count,
        )

        min_price, max_price = get_price_range(
            event_category,
            league,
        )

        for row_index, quantity in enumerate(quantities):

            # Guarantee some ticket sales occur during July 2026.
            # This makes the later "last month" NLQ test meaningful
            # when evaluated in August 2026.
            if (
                event_date.year == 2026
                and event_date.month == 7
                and row_index < 3
            ):
                max_days_back = min(
                    event_date.day - 1,
                    10,
                )

                days_back = random.randint(
                    0,
                    max_days_back,
                )

            else:
                days_back = random.randint(
                    0,
                    150,
                )

            sale_date = event_date - timedelta(
                days=days_back
            )

            base_price = random.uniform(
                min_price,
                max_price,
            )

            price_multiplier = random.uniform(
                0.85,
                1.15,
            )

            unit_price = round(
                max(
                    5.0,
                    base_price * price_multiplier,
                ),
                2,
            )

            sales.append(
                (
                    sale_id,
                    event_id,
                    sale_date.isoformat(),
                    quantity,
                    unit_price,
                )
            )

            sale_id += 1

    conn.executemany(
        """
        INSERT INTO ticket_sales (
            sale_id,
            event_id,
            sale_date,
            quantity,
            unit_price
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        sales,
    )

    return sales


def create_indexes(conn):
    conn.executescript(
        """
        CREATE INDEX idx_events_venue_id
            ON events(venue_id);

        CREATE INDEX idx_events_event_date
            ON events(event_date);

        CREATE INDEX idx_events_category
            ON events(event_category);

        CREATE INDEX idx_events_home_team
            ON events(home_team);

        CREATE INDEX idx_events_away_team
            ON events(away_team);

        CREATE INDEX idx_ticket_sales_event_id
            ON ticket_sales(event_id);

        CREATE INDEX idx_ticket_sales_sale_date
            ON ticket_sales(sale_date);
        """
    )


def print_summary(conn, db_path):
    venue_count = conn.execute(
        "SELECT COUNT(*) FROM venues"
    ).fetchone()[0]

    event_count = conn.execute(
        "SELECT COUNT(*) FROM events"
    ).fetchone()[0]

    sales_count = conn.execute(
        "SELECT COUNT(*) FROM ticket_sales"
    ).fetchone()[0]

    event_min, event_max = conn.execute(
        """
        SELECT
            MIN(event_date),
            MAX(event_date)
        FROM events
        """
    ).fetchone()

    sale_min, sale_max = conn.execute(
        """
        SELECT
            MIN(sale_date),
            MAX(sale_date)
        FROM ticket_sales
        """
    ).fetchone()

    category_counts = conn.execute(
        """
        SELECT
            event_category,
            COUNT(*)
        FROM events
        GROUP BY event_category
        ORDER BY event_category
        """
    ).fetchall()

    nets_home_games = conn.execute(
        """
        SELECT COUNT(*)
        FROM events
        WHERE home_team = 'Brooklyn Nets'
        """
    ).fetchone()[0]

    liberty_games = conn.execute(
        """
        SELECT COUNT(*)
        FROM events
        WHERE home_team = 'New York Liberty'
           OR away_team = 'New York Liberty'
        """
    ).fetchone()[0]

    barclays_events = conn.execute(
        """
        SELECT COUNT(*)
        FROM events e
        JOIN venues v
            ON e.venue_id = v.venue_id
        WHERE v.venue_name = 'Barclays Center'
        """
    ).fetchone()[0]

    print(f"Created database: {db_path}")
    print()

    print("Rows created:")
    print(f"  venues: {venue_count:,}")
    print(f"  events: {event_count:,}")
    print(f"  ticket_sales: {sales_count:,}")
    print()

    print("Event date range:")
    print(f"  {event_min} to {event_max}")
    print()

    print("Ticket sale date range:")
    print(f"  {sale_min} to {sale_max}")
    print()

    print("Events by category:")

    for category, count in category_counts:
        print(f"  {category}: {count}")

    print()

    print(
        f"Brooklyn Nets home games: "
        f"{nets_home_games}"
    )

    print(
        f"New York Liberty games: "
        f"{liberty_games}"
    )

    print(
        f"Barclays Center events: "
        f"{barclays_events}"
    )


def main():
    random.seed(RANDOM_SEED)

    project_root = Path(__file__).resolve().parents[1]

    data_dir = project_root / "data"

    db_path = data_dir / "ticketing.db"

    data_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Recreate the database on every run so the output
    # remains deterministic.
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)

    conn.execute(
        "PRAGMA foreign_keys = ON;"
    )

    try:
        with conn:
            create_tables(conn)

            venue_ids = insert_venues(conn)

            events = generate_events(
                conn,
                venue_ids,
            )

            generate_ticket_sales(
                conn,
                events,
            )

            create_indexes(conn)

        print_summary(
            conn,
            db_path,
        )

    finally:
        conn.close()


if __name__ == "__main__":
    main()