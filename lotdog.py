import pygame
import sys
import mysql.connector

pygame.init()

# --- DATABASE CONNECTION ---
# Update host if not running MySQL locally
conn = mysql.connector.connect(
    host="localhost",
    user=,       # insert your MySQL username here
    password=,   # insert your MySQL password here
    database="lotdog"
)
cursor = conn.cursor()

# --- DISPLAY SETTINGS ---
WIDTH, HEIGHT = 394, 700
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Lot Dawg")

# --- COLOR PALETTE ---
LBLUE = (148, 199, 200)   # light blue — default button / open space
BLUE  = (0, 48, 135)      # dark blue — hover state / paid space
RED   = (203, 51, 59)     # red — occupied/paid space
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
LGREY = (184, 184, 184)   # grey — reserved space / inactive input border

# --- FONTS ---
BIG_FONT   = pygame.font.SysFont('corbel', 42)
MED_FONT   = pygame.font.SysFont('corbel', 36)
SMALL_FONT = pygame.font.SysFont('corbel', 22)

# --- GLOBAL STATE ---
# Tracks the currently signed-in user
current_user = None

# Sample users for development/testing — replace with live DB queries
USERS = [
    {'id': 'u1', 'name': 'Alice', 'role': 'Customer'},
    {'id': 'u2', 'name': 'Bob',   'role': 'Customer'},
    {'id': 'u3', 'name': 'Carl',  'role': 'Customer'},
    {'id': 'u4', 'name': 'Dana',  'role': 'Attendant'},
    {'id': 'u5', 'name': 'Eve',   'role': 'TCO'},
]

# In-memory parking space state — replace with live DB queries
# Statuses: "open" | "reserved" | "paid" | "potential" (selected but not yet reserved)
SPACES = [
    {"status": "paid",     "user": "u1"},
    {"status": "paid",     "user": "u1"},
    {"status": "reserved", "user": "u2"},
    {"status": "reserved", "user": "u2"},
    {"status": "open",     "user": None},
    {"status": "open",     "user": None},
    {"status": "paid",     "user": "u1"},
    {"status": "open",     "user": None},
    {"status": "reserved", "user": "u2"},
    {"status": "open",     "user": None},
    {"status": "open",     "user": None},
    {"status": "open",     "user": None},
    {"status": "open",     "user": None},
    {"status": "open",     "user": None},
    {"status": "paid",     "user": "u1"},
    {"status": "open",     "user": None},
    {"status": "open",     "user": None},
    {"status": "open",     "user": None},
    {"status": "open",     "user": None},
    {"status": "open",     "user": None},
]


# =============================================================================
# UI COMPONENT CLASSES
# =============================================================================

class Button:
    """A clickable button that changes color on hover."""

    def __init__(self, rect, text, font=MED_FONT):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = font

    def draw(self, surface):
        mouse_pos = pygame.mouse.get_pos()
        color = BLUE if self.rect.collidepoint(mouse_pos) else LBLUE
        pygame.draw.rect(surface, color, self.rect)
        text_surf = self.font.render(self.text, True, BLACK)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def clicked(self, event):
        """Returns True if this button was left-clicked."""
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )


class TextBox:
    """A single-line text input field with placeholder support."""

    def __init__(self, rect, font, placeholder="", max_len=50):
        self.rect = pygame.Rect(rect)
        self.font = font
        self.text = ""
        self.placeholder = placeholder
        self.active = False
        self.max_len = max_len

    def handle_event(self, event):
        """Handles click activation and keyboard input. Returns text on Enter."""
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)

        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_RETURN:
                return self.text
            elif len(self.text) < self.max_len:
                self.text += event.unicode

        return None

    def draw(self, surface):
        color = BLUE if self.active else LGREY
        pygame.draw.rect(surface, color, self.rect, 6)

        display = self.text if self.text else self.placeholder
        text_color = BLACK if self.text else WHITE
        surf = self.font.render(display, True, text_color)
        surface.blit(surf, (self.rect.x + 8, self.rect.y + 8))


class Dropdown:
    """A dropdown menu for selecting from a list of options."""

    def __init__(self, rect, options, font, bg=WHITE, border=BLACK, hover=LBLUE, placeholder="Select"):
        self.rect = pygame.Rect(rect)
        self.options = options
        self.font = font
        self.bg = bg
        self.border = border
        self.hover = hover
        self.open = False
        self.selected = None
        self.placeholder = placeholder

    def handle_event(self, event):
        """Toggles open/close and returns the selected option string, or None."""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.open = not self.open
                return None

            if self.open:
                for i, option_rect in enumerate(self._option_rects()):
                    if option_rect.collidepoint(event.pos):
                        self.selected = i
                        self.open = False
                        return self.options[i]
                self.open = False

        return None

    def _option_rects(self):
        """Returns a list of Rects for each dropdown option row."""
        return [
            pygame.Rect(self.rect.x, self.rect.y + (i + 1) * self.rect.height,
                        self.rect.width, self.rect.height)
            for i in range(len(self.options))
        ]

    def draw(self, surface):
        mouse = pygame.mouse.get_pos()

        # Draw main box
        pygame.draw.rect(surface, self.bg, self.rect)
        pygame.draw.rect(surface, self.border, self.rect, 2)

        if not self.options:
            return

        label = self.options[self.selected] if self.selected is not None else self.placeholder
        text_color = BLACK if self.selected is not None else LGREY
        surface.blit(self.font.render(label, True, text_color), (self.rect.x + 8, self.rect.y + 8))

        # Draw dropdown arrow indicator
        surface.blit(self.font.render("v", True, BLACK), (self.rect.right - 20, self.rect.y + 8))

        # Draw option rows when open
        if self.open:
            for i, r in enumerate(self._option_rects()):
                color = self.hover if r.collidepoint(mouse) else self.bg
                pygame.draw.rect(surface, color, r)
                pygame.draw.rect(surface, self.border, r, 2)
                surface.blit(self.font.render(self.options[i], True, BLACK), (r.x + 8, r.y + 8))


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_user_reservations(user_id):
    """Returns a list of spot labels (e.g. 'Spot 3') reserved by the given user."""
    return [f"Spot {i+1}" for i, s in enumerate(SPACES)
            if s["status"] == "reserved" and s["user"] == user_id]


def get_user_paid(user_id):
    """Returns a list of spot labels (e.g. 'Spot 1') paid for by the given user."""
    return [f"Spot {i+1}" for i, s in enumerate(SPACES)
            if s["status"] == "paid" and s["user"] == user_id]


def draw_notification(notification, notification_end):
    """Draws a temporary banner notification if still within its display window."""
    if notification and pygame.time.get_ticks() < notification_end:
        rect = pygame.Rect(40, 80, 310, 50)
        pygame.draw.rect(SCREEN, BLUE, rect, border_radius=8)
        text = SMALL_FONT.render(notification, True, WHITE)
        SCREEN.blit(text, text.get_rect(center=rect.center))


def draw_spaces(cols, size, gap, start_x, start_y):
    """Draws the parking space grid using color to indicate status."""
    status_colors = {
        'paid':      RED,
        'reserved':  LGREY,
        'potential': BLUE,   # space selected by driver but not yet confirmed
    }
    for i, space in enumerate(SPACES):
        row, col = divmod(i, cols)
        rect = pygame.Rect(
            start_x + col * (size + gap),
            start_y + row * (size + gap),
            size, size
        )
        color = status_colors.get(space["status"], LBLUE)  # default LBLUE = open
        pygame.draw.rect(SCREEN, color, rect)


# =============================================================================
# SCREEN FUNCTIONS
# =============================================================================

def menu_screen():
    """Landing screen with Sign-In and Sign-Up options."""
    sign_in_btn = Button((77, 280, 240, 70), "Sign-In")
    sign_up_btn = Button((77, 360, 240, 70), "Sign-Up")

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return 'quit'
            if sign_in_btn.clicked(event):
                return 'sign in'
            if sign_up_btn.clicked(event):
                return 'sign up'

        SCREEN.fill(WHITE)
        SCREEN.blit(BIG_FONT.render("Welcome", True, BLACK), (120, 100))
        SCREEN.blit(BIG_FONT.render("USER", True, BLACK), (150, 150))
        sign_in_btn.draw(SCREEN)
        sign_up_btn.draw(SCREEN)
        pygame.display.flip()


def sign_in_screen():
    """Authenticates a user by ID and routes to the appropriate role screen."""
    back_btn   = Button((30, 10, 70, 40), 'Back', SMALL_FONT)
    user_id_tb = TextBox((175, 250, 150, 40), SMALL_FONT, 'Enter USER ID')

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return 'quit'
            if back_btn.clicked(event):
                return 'menu'

            result = user_id_tb.handle_event(event)
            if result:
                user = next((u for u in USERS if u['id'] == result), None)
                if user:
                    global current_user
                    current_user = user
                    role_routes = {'Customer': 'customer', 'Attendant': 'attendant', 'TCO': 'tco'}
                    return role_routes.get(user['role'], 'menu')
                else:
                    user_id_tb.text = ""  # clear input on failed lookup

        SCREEN.fill(WHITE)
        SCREEN.blit(BIG_FONT.render("Please", True, BLACK), (143, 100))
        SCREEN.blit(BIG_FONT.render("Sign In", True, BLACK), (140, 150))
        SCREEN.blit(MED_FONT.render("User ID:", True, BLACK), (55, 250))
        back_btn.draw(SCREEN)
        user_id_tb.draw(SCREEN)
        pygame.display.flip()


def sign_up_screen():
    """Allows a new user to select their role. Full registration to be implemented."""
    back_btn = Button((30, 10, 70, 40), 'Back', SMALL_FONT)
    role_dd  = Dropdown((70, 250, 250, 45), ['Customer', 'Attendant', 'Admin', 'TCO'], SMALL_FONT)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return 'quit'
            role_dd.handle_event(event)
            if back_btn.clicked(event):
                return 'menu'

        SCREEN.fill(WHITE)
        SCREEN.blit(BIG_FONT.render("Please", True, BLACK), (143, 100))
        SCREEN.blit(BIG_FONT.render("Select  Your", True, BLACK), (110, 150))
        SCREEN.blit(BIG_FONT.render("Role", True, BLACK), (160, 200))
        back_btn.draw(SCREEN)
        role_dd.draw(SCREEN)
        pygame.display.flip()


def customer_screen():
    """
    Customer view: shows the parking lot grid.
    Clicking an open space marks it as 'potential'; the Reserve button confirms it.
    """
    reserve_btn = Button((100, 620, 200, 55), "Reserve", SMALL_FONT)
    profile_btn = Button((30, 10, 70, 40), 'Profile', SMALL_FONT)

    cols, size, gap = 5, 50, 12
    start_x, start_y = 40, 200

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return 'quit'
            if profile_btn.clicked(event):
                return 'profile'

            if event.type == pygame.MOUSEBUTTONDOWN:
                # Confirm all 'potential' spaces as reserved
                if reserve_btn.clicked(event):
                    for space in SPACES:
                        if space['status'] == 'potential':
                            space['status'] = 'reserved'
                            space['user'] = current_user['id']

                # Toggle individual space between open and potential
                for i in range(len(SPACES)):
                    row, col = divmod(i, cols)
                    rect = pygame.Rect(
                        start_x + col * (size + gap),
                        start_y + row * (size + gap),
                        size, size
                    )
                    if rect.collidepoint(event.pos):
                        space = SPACES[i]
                        if space['status'] == 'open':
                            space['status'] = 'potential'
                        elif space['status'] == 'potential':
                            space['status'] = 'open'

        SCREEN.fill(WHITE)
        SCREEN.blit(BIG_FONT.render(f"Welcome {current_user['name']}", True, BLACK), (77, 100))
        draw_spaces(cols, size, gap, start_x, start_y)
        reserve_btn.draw(SCREEN)
        profile_btn.draw(SCREEN)
        pygame.display.flip()


def profile_screen():
    """
    Customer profile view: shows current reservations and paid spots.
    Allows the user to pay for or cancel a selected reservation.
    """
    back_btn   = Button((30, 10, 70, 40), 'Back', SMALL_FONT)
    pay_btn    = Button((100, 600, 200, 55), 'Pay', SMALL_FONT)
    cancel_btn = Button((100, 540, 200, 55), 'Cancel', SMALL_FONT)

    notification = None
    notification_end = 0
    selected_reservation = None

    reservations_dd = Dropdown((70, 250, 250, 45), [], SMALL_FONT, placeholder='Your Reservations')
    paid_dd         = Dropdown((70, 450, 250, 45), [], SMALL_FONT, placeholder='Paid Spots')

    while True:
        # Refresh dropdowns each frame to reflect any state changes
        reservations = get_user_reservations(current_user['id'])
        paid         = get_user_paid(current_user['id'])

        new_res  = reservations if reservations else ["No Reservations"]
        new_paid = paid if paid else ["Not Applicable"]

        if reservations_dd.options != new_res:
            reservations_dd.options = new_res
            reservations_dd.selected = None

        if paid_dd.options != new_paid:
            paid_dd.options = new_paid
            paid_dd.selected = None

        if not reservations:
            selected_reservation = None

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return 'quit'
            if back_btn.clicked(event):
                return 'customer'

            choice = reservations_dd.handle_event(event)
            paid_dd.handle_event(event)

            if choice:
                selected_reservation = choice

            if pay_btn.clicked(event) and selected_reservation:
                spot = int(selected_reservation.split()[1]) - 1
                SPACES[spot]['status'] = 'paid'
                notification = "Payment Successful"
                notification_end = pygame.time.get_ticks() + 2000

            if cancel_btn.clicked(event) and selected_reservation:
                spot = int(selected_reservation.split()[1]) - 1
                SPACES[spot]['status'] = 'open'
                SPACES[spot]['user'] = None
                notification = "Reservation Cancelled"
                notification_end = pygame.time.get_ticks() + 2000

        SCREEN.fill(WHITE)
        SCREEN.blit(BIG_FONT.render("Profile", True, BLACK), (120, 130))
        SCREEN.blit(BIG_FONT.render("Reservations", True, BLACK), (70, 200))
        SCREEN.blit(BIG_FONT.render("Paid Spots", True, BLACK), (70, 400))
        back_btn.draw(SCREEN)
        cancel_btn.draw(SCREEN)
        pay_btn.draw(SCREEN)
        reservations_dd.draw(SCREEN)
        paid_dd.draw(SCREEN)
        draw_notification(notification, notification_end)
        pygame.display.flip()


def attendant_screen():
    """
    Parking attendant view: shows the full lot grid.
    Attendants can open/close the gate and manually toggle space status.
    """
    open_btn  = Button((70, 120, 120, 45), 'Open Gate', SMALL_FONT)
    close_btn = Button((210, 120, 120, 45), 'Close Gate', SMALL_FONT)

    cols, size, gap = 5, 50, 12
    start_x, start_y = 40, 200

    notification = None
    notification_end = 0

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return 'quit'
            if open_btn.clicked(event):
                notification = "Gate Opened"
                notification_end = pygame.time.get_ticks() + 2000
            if close_btn.clicked(event):
                notification = "Gate Closed"
                notification_end = pygame.time.get_ticks() + 2000

            # Toggle space between open and paid on click
            if event.type == pygame.MOUSEBUTTONDOWN:
                for i in range(len(SPACES)):
                    row, col = divmod(i, cols)
                    rect = pygame.Rect(
                        start_x + col * (size + gap),
                        start_y + row * (size + gap),
                        size, size
                    )
                    if rect.collidepoint(event.pos):
                        space = SPACES[i]
                        if space['status'] == 'open':
                            space['status'] = 'paid'
                        elif space['status'] == 'paid':
                            space['status'] = 'open'
                        space['user'] = None

        SCREEN.fill(WHITE)
        SCREEN.blit(BIG_FONT.render(f"Welcome {current_user['name']}", True, BLACK), (70, 60))
        open_btn.draw(SCREEN)
        close_btn.draw(SCREEN)
        draw_spaces(cols, size, gap, start_x, start_y)
        draw_notification(notification, notification_end)
        pygame.display.flip()


def tco_screen():
    """
    Traffic Control Officer view: shows occupancy stats and traffic level.
    TCOs can open/close the gate and cycle through preset alert messages.
    """
    open_btn  = Button((50, 120, 120, 40), 'Open Gate', SMALL_FONT)
    close_btn = Button((200, 120, 120, 40), 'Close Gate', SMALL_FONT)
    alert_btn = Button((120, 170, 150, 40), 'Alert', SMALL_FONT)

    alerts = ["Lot Full", "Heavy Traffic", "Accident", "All Clear"]
    alert_index = 0

    notification = None
    notification_end = 0

    while True:
        # Calculate occupancy and derive traffic level
        taken   = sum(1 for s in SPACES if s['status'] != 'open')
        total   = len(SPACES)
        percent = taken / total
        traffic = "HIGH" if percent > 0.7 else "MED" if percent > 0.3 else "LOW"

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return 'quit'
            if open_btn.clicked(event):
                notification = "Gate Opened"
                notification_end = pygame.time.get_ticks() + 2000
            if close_btn.clicked(event):
                notification = "Gate Closed"
                notification_end = pygame.time.get_ticks() + 2000
            if alert_btn.clicked(event):
                notification = alerts[alert_index]
                alert_index = (alert_index + 1) % len(alerts)
                notification_end = pygame.time.get_ticks() + 2000

        SCREEN.fill(WHITE)
        SCREEN.blit(BIG_FONT.render("Traffic Control", True, BLACK), (80, 60))
        SCREEN.blit(SMALL_FONT.render(f"Occupancy: {taken}/{total}   Traffic: {traffic}", True, BLACK), (60, 95))
        open_btn.draw(SCREEN)
        close_btn.draw(SCREEN)
        alert_btn.draw(SCREEN)
        draw_notification(notification, notification_end)
        pygame.display.flip()


# =============================================================================
# MAIN LOOP
# =============================================================================
# Routes between screens based on the string returned by each screen function.
# Returning 'quit' from any screen exits the application.

current = 'menu'

while current != 'quit':
    if current == 'menu':
        current = menu_screen()
    elif current == 'sign in':
        current = sign_in_screen()
    elif current == 'sign up':
        current = sign_up_screen()
    elif current == 'customer':
        current = customer_screen()
    elif current == 'profile':
        current = profile_screen()
    elif current == 'attendant':
        current = attendant_screen()
    elif current == 'tco':
        current = tco_screen()

pygame.quit()
sys.exit()