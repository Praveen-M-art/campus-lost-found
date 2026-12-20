"""
Lost Item Matching System — Streamlit user interface.

Run with: streamlit run app.py

Logic lives in:
  - item_models.py
  - storage.py
  - matching.py
  - exceptions.py

Photo storage: Cloudinary
"""

import streamlit as st
import cloudinary
import cloudinary.uploader

from datetime import date

from exceptions import InvalidItemError, ItemNotFoundError, StorageError
from item_models import CATEGORIES, LostItem, FoundItem
from storage import StorageManager
from matching import MatchingSystem


# ----------------------------------------------------------------------
# PAGE SETUP
# ----------------------------------------------------------------------

st.set_page_config(
    page_title="Lost & Found — Item Matching System",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ----------------------------------------------------------------------
# STYLING
# ----------------------------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #0a1628;
        color: #dbe4f0;
    }

    h1, h2, h3, h4 {
        color: #f8fafc !important;
        font-weight: 700;
    }

    p, label, span, li {
        color: #c7d3e4;
    }

    section[data-testid="stSidebar"] {
        background-color: #0d1d35;
        border-right: 1px solid #1e3a5f;
    }

    section[data-testid="stSidebar"] * {
        color: #c7d3e4;
    }

    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #122344 0%, #0e1c38 100%);
        border: 1px solid #1e3a5f;
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: 0 4px 14px rgba(0,0,0,0.35);
    }

    div[data-testid="stMetric"] label {
        color: #7dd3fc !important;
        font-weight: 600;
    }

    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #f8fafc !important;
    }

    .stTextInput input,
    .stTextArea textarea,
    div[data-testid="stDateInput"] input,
    .stSelectbox div[data-baseweb="select"] > div {
        background-color: #0e1c38 !important;
        color: #e2e8f0 !important;
        border: 1px solid #25436b !important;
        border-radius: 8px !important;
    }

    .stTextInput label,
    .stTextArea label,
    .stSelectbox label,
    div[data-testid="stDateInput"] label {
        color: #93c5fd !important;
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #06b6d4, #0891b2);
        color: #04121f;
        font-weight: 700;
        border: none;
        border-radius: 10px;
        padding: 10px 26px;
    }

    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(90deg, #22d3ee, #06b6d4);
        transform: translateY(-1px);
        box-shadow: 0 6px 16px rgba(6,182,212,0.35);
    }

    .stButton > button[kind="secondary"] {
        background: transparent;
        color: #fb923c;
        font-weight: 600;
        border: 1.5px solid #fb923c;
        border-radius: 10px;
    }

    .stButton > button[kind="secondary"]:hover {
        background: rgba(251,146,60,0.12);
    }

    .item-card {
        background: #10203d;
        border: 1px solid #1e3a5f;
        border-radius: 14px;
        padding: 18px 22px;
        margin-bottom: 14px;
        box-shadow: 0 4px 14px rgba(0,0,0,0.3);
    }

    .item-card.lost {
        border-left: 5px solid #fb923c;
    }

    .item-card.found {
        border-left: 5px solid #22d3ee;
    }

    .item-card h4 {
        margin: 0 0 8px 0;
    }

    .badge {
        display: inline-block;
        padding: 2px 12px;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.5px;
    }

    .badge.lost {
        background: rgba(251,146,60,0.15);
        color: #fb923c;
        border: 1px solid #fb923c;
    }

    .badge.found {
        background: rgba(34,211,238,0.12);
        color: #22d3ee;
        border: 1px solid #22d3ee;
    }

    .card-meta {
        color: #8fa3bf;
        font-size: 0.88rem;
        margin: 2px 0;
    }

    .score-track {
        background: #1e3a5f;
        border-radius: 999px;
        height: 12px;
        overflow: hidden;
    }

    .score-fill {
        background: linear-gradient(90deg, #06b6d4, #2dd4bf, #fb923c);
        height: 100%;
        border-radius: 999px;
    }

    details[data-testid="stExpander"] {
        background: #10203d;
        border: 1px solid #1e3a5f;
        border-radius: 12px;
    }

    details[data-testid="stExpander"] summary {
        color: #e2e8f0 !important;
    }

    hr {
        border-color: #1e3a5f;
    }
</style>
""", unsafe_allow_html=True)


# ----------------------------------------------------------------------
# SHARED MANAGERS
# ----------------------------------------------------------------------

if "storage" not in st.session_state:
    st.session_state.storage = StorageManager()

if "matcher" not in st.session_state:
    st.session_state.matcher = MatchingSystem()

storage: StorageManager = st.session_state.storage
matcher: MatchingSystem = st.session_state.matcher


# ----------------------------------------------------------------------
# CLOUDINARY PHOTO UPLOAD
# ----------------------------------------------------------------------

MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB


def upload_photo(uploaded_file):
    """
    Upload a selected photo to Cloudinary.
    Return its secure online URL.
    """

    if uploaded_file is None:
        return ""

    if uploaded_file.size > MAX_IMAGE_SIZE:
        raise ValueError("Photo size must be 5 MB or less.")

    try:
        cloud_settings = st.secrets["cloudinary"]

        cloud_name = cloud_settings["cloud_name"]
        api_key = cloud_settings["api_key"]
        api_secret = cloud_settings["api_secret"]

        if not all([cloud_name, api_key, api_secret]):
            raise ValueError("Cloudinary settings are incomplete.")

        cloudinary.config(
            cloud_name=cloud_name,
            api_key=api_key,
            api_secret=api_secret,
            secure=True,
        )

        result = cloudinary.uploader.upload(
            uploaded_file,
            folder="lost_found_items",
            resource_type="image",
        )

        image_url = result.get("secure_url")

        if not image_url:
            raise RuntimeError("Cloudinary did not return an image URL.")

        return image_url

    except Exception as exc:
        raise RuntimeError(
            "Photo upload failed. Please check Cloudinary settings "
            "and try again."
        ) from exc


def get_selected_photo(camera_photo, gallery_photo):
    """Camera photo takes priority if both are selected."""

    if camera_photo is not None:
        return camera_photo

    return gallery_photo


# ----------------------------------------------------------------------
# LOAD ITEMS
# ----------------------------------------------------------------------

def load_items(show_error=True):
    try:
        items = storage.get_all()
        corrupted = storage.get_corrupted_count()

        if corrupted:
            st.warning(
                f"{corrupted} corrupted line(s) were found in items.txt "
                "and skipped. You can remove them from the Settings "
                "section below."
            )

        return items

    except StorageError as exc:
        if show_error:
            st.error(f"Storage problem: {exc}")

        return []


# ----------------------------------------------------------------------
# SIDEBAR NAVIGATION
# ----------------------------------------------------------------------

st.sidebar.title("🔍 Lost & Found")
st.sidebar.caption("Intelligent Item Matching System")

page_options = [
    "📊 Dashboard",
    "📤 Report Lost Item",
    "📥 Report Found Item",
    "📋 All Reports",
    "🔗 Possible Matches",
]

if "page" not in st.session_state:
    st.session_state["page"] = "📊 Dashboard"

if "next_page" in st.session_state:
    st.session_state["page"] = st.session_state.pop("next_page")

page = st.sidebar.radio(
    "Navigation",
    page_options,
    key="page",
)

st.sidebar.markdown("---")
st.sidebar.caption(
    "College mini-project — Python · Streamlit · file storage"
)


# ----------------------------------------------------------------------
# REUSABLE ITEM CARD
# ----------------------------------------------------------------------

def render_item_card(item, show_delete=False):

    record_type = "lost" if isinstance(item, LostItem) else "found"

    label = "🔴 LOST" if record_type == "lost" else "🟢 FOUND"

    if record_type == "lost":
        extra = (
            f"<p class='card-meta'>👤 Reported by: "
            f"{item.owner_name or 'Anonymous'}</p>"
        )
    else:
        extra = (
            f"<p class='card-meta'>👤 Found by: "
            f"{item.finder_name or 'Anonymous'}"
            f" &nbsp;·&nbsp; 📍 Held at: "
            f"{item.current_place or 'Not specified'}</p>"
        )

    st.markdown(f"""
    <div class="item-card {record_type}">
      <h4>{item.name} &nbsp;
      <span class="badge {record_type}">{label}</span></h4>

      <p class="card-meta">
      🗂 {item.category} &nbsp;·&nbsp; 🆔 {item.item_id}
      </p>

      <p class="card-meta">
      📍 {item.location} &nbsp;·&nbsp; 📅 {item.date}
      </p>

      <p style="margin:8px 0 0 0;">{item.description}</p>

      {extra}
    </div>
    """, unsafe_allow_html=True)

    if item.image_url:
        st.image(
            item.image_url,
            caption=f"Photo of {item.name}",
            width=300,
        )


# ======================================================================
# PAGE 1 — DASHBOARD
# ======================================================================

if page == "📊 Dashboard":

    st.title("📊 Dashboard")

    st.markdown(
        "Welcome to the campus **Lost & Found** system."
    )

    try:
        counts = storage.counts()

    except StorageError as exc:
        st.error(f"Storage problem: {exc}")

        counts = {
            "lost": 0,
            "found": 0,
            "total": 0,
        }

    items = load_items()
    matches = matcher.find_matches(items)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("📤 Lost items", counts["lost"])
    col2.metric("📥 Found items", counts["found"])
    col3.metric("🔗 Possible matches", len(matches))
    col4.metric("📁 Total reports", counts["total"])

    st.markdown("---")

    st.subheader("What would you like to do?")

    nav1, nav2, nav3, nav4 = st.columns(4)

    if nav1.button(
        "📤 Report a Lost Item",
        use_container_width=True,
        type="primary",
    ):
        st.session_state["next_page"] = "📤 Report Lost Item"
        st.rerun()

    if nav2.button(
        "📥 Report a Found Item",
        use_container_width=True,
        type="primary",
    ):
        st.session_state["next_page"] = "📥 Report Found Item"
        st.rerun()

    if nav3.button(
        "📋 View All Reports",
        use_container_width=True,
    ):
        st.session_state["next_page"] = "📋 All Reports"
        st.rerun()

    if nav4.button(
        "🔗 View Possible Matches",
        use_container_width=True,
    ):
        st.session_state["next_page"] = "🔗 Possible Matches"
        st.rerun()

    if counts["total"] == 0:
        st.info(
            "No reports yet. Start by reporting a lost or found item "
            "using the buttons above or the navigation menu."
        )


# ======================================================================
# PAGE 2 — REPORT A LOST ITEM
# ======================================================================

if page == "📤 Report Lost Item":

    st.title("📤 Report a Lost Item")

    st.markdown(
        "Fill in the details of the item you have lost. "
        "All fields are required except your name and photo."
    )

    with st.form("lost_form", clear_on_submit=True):

        name = st.text_input(
            "Item name *",
            placeholder="e.g. Black water bottle",
        )

        category = st.selectbox(
            "Category *",
            ["Select a category..."] + list(CATEGORIES),
        )

        description = st.text_area(
            "Description *",
            height=90,
            placeholder="Colour, brand, stickers, contents, anything identifying...",
        )

        location = st.text_input(
            "Lost location *",
            placeholder="e.g. Main library, 2nd floor",
        )

        col_date, col_owner = st.columns(2)

        lost_date = col_date.date_input(
            "Lost date *",
            value=date.today(),
            max_value=date.today(),
        )

        owner_name = col_owner.text_input(
            "Your name (optional)",
            placeholder="Leave blank to stay anonymous",
        )

        st.markdown("### 📸 Add an item photo (optional)")

        camera_photo = st.camera_input(
            "Take a photo using your camera",
            key="lost_camera",
        )

        gallery_photo = st.file_uploader(
            "Or choose a photo from your gallery",
            type=["jpg", "jpeg", "png", "webp"],
            key="lost_gallery",
        )

        submitted = st.form_submit_button(
            "🚀 Submit Lost Report",
            type="primary",
            use_container_width=True,
        )

    if submitted:

        if category == "Select a category...":

            st.error("Please choose a category from the list.")

        else:

            selected_photo = get_selected_photo(
                camera_photo,
                gallery_photo,
            )

            try:

                image_url = upload_photo(selected_photo)

                item = storage.add_lost(
                    name=name,
                    category=category,
                    description=description,
                    location=location,
                    date_str=lost_date.isoformat(),
                    owner_name=owner_name,
                    image_url=image_url,
                )

            except InvalidItemError as exc:

                st.error(f"❌ Could not save the report: {exc}")

            except StorageError as exc:

                st.error(f"❌ Storage problem: {exc}")

            except (ValueError, RuntimeError) as exc:

                st.error(f"❌ {exc}")

            else:

                st.success(
                    f"✅ Lost report saved with ID **{item.item_id}**! "
                    "Check the Possible Matches page to see if it has been found."
                )

                if image_url:
                    st.image(image_url, caption="Uploaded item photo", width=250)


# ======================================================================
# PAGE 3 — REPORT A FOUND ITEM
# ======================================================================

if page == "📥 Report Found Item":

    st.title("📥 Report a Found Item")

    st.markdown(
        "Found something on campus? Report it here so the owner can find it."
    )

    with st.form("found_form", clear_on_submit=True):

        name = st.text_input(
            "Item name *",
            placeholder="e.g. Physics textbook",
        )

        category = st.selectbox(
            "Category *",
            ["Select a category..."] + list(CATEGORIES),
        )

        description = st.text_area(
            "Description *",
            height=90,
            placeholder="Colour, brand, condition, any identifying marks...",
        )

        location = st.text_input(
            "Found location *",
            placeholder="e.g. Canteen entrance",
        )

        col1, col2 = st.columns(2)

        found_date = col1.date_input(
            "Found date *",
            value=date.today(),
            max_value=date.today(),
        )

        finder_name = col2.text_input(
            "Your name (optional)",
            placeholder="Leave blank to stay anonymous",
        )

        current_place = st.text_input(
            "Where is the item now? (optional)",
            placeholder="e.g. Security office, Block A",
        )

        st.markdown("### 📸 Add an item photo (optional)")

        camera_photo = st.camera_input(
            "Take a photo using your camera",
            key="found_camera",
        )

        gallery_photo = st.file_uploader(
            "Or choose a photo from your gallery",
            type=["jpg", "jpeg", "png", "webp"],
            key="found_gallery",
        )

        submitted = st.form_submit_button(
            "🚀 Submit Found Report",
            type="primary",
            use_container_width=True,
        )

    if submitted:

        if category == "Select a category...":

            st.error("Please choose a category from the list.")

        else:

            selected_photo = get_selected_photo(
                camera_photo,
                gallery_photo,
            )

            try:

                image_url = upload_photo(selected_photo)

                item = storage.add_found(
                    name=name,
                    category=category,
                    description=description,
                    location=location,
                    date_str=found_date.isoformat(),
                    finder_name=finder_name,
                    current_place=current_place,
                    image_url=image_url,
                )

            except InvalidItemError as exc:

                st.error(f"❌ Could not save the report: {exc}")

            except StorageError as exc:

                st.error(f"❌ Storage problem: {exc}")

            except (ValueError, RuntimeError) as exc:

                st.error(f"❌ {exc}")

            else:

                st.success(
                    f"✅ Found report saved with ID **{item.item_id}**! "
                    "Thank you!"
                )

                if image_url:
                    st.image(image_url, caption="Uploaded item photo", width=250)


# ======================================================================
# PAGE 4 — ALL REPORTS
# ======================================================================

if page == "📋 All Reports":

    st.title("📋 All Reports")

    st.markdown(
        "Search, view and manage every lost and found report."
    )

    items = load_items()

    col_search, col_filter = st.columns([3, 1])

    query = col_search.text_input(
        "🔎 Search by item name or location",
        placeholder="Type to search...",
    )

    record_filter = col_filter.selectbox(
        "Show",
        ["All", "Lost only", "Found only"],
    )

    try:

        results = storage.search(
            query,
            record_type=record_filter.lower().replace(" only", ""),
        )

    except StorageError as exc:

        st.error(f"Storage problem: {exc}")
        results = []

    st.markdown(f"**{len(results)}** report(s) found.")

    st.markdown("---")

    if not results:

        st.info(
            "No reports match your search. "
            "Try a different word, or add a new report."
        )

    for item in results:

        with st.container():

            render_item_card(item)

            confirm_key = f"confirm_{item.item_id}"
            btn_key = f"delete_{item.item_id}"

            dcol1, dcol2 = st.columns([1, 1])

            if dcol1.button(
                "🗑 Delete this report",
                key=btn_key,
            ):

                st.session_state[confirm_key] = True
                st.rerun()

            if st.session_state.get(confirm_key):

                st.warning(
                    f"⚠️ Are you sure you want to permanently delete "
                    f"**{item.name}** ({item.item_id})? "
                    "This cannot be undone."
                )

                ccol1, ccol2, ccol3 = st.columns([1, 1, 2])

                if ccol1.button(
                    "✅ Yes, delete it",
                    key=f"confirm_delete_{item.item_id}",
                ):
                    storage.delete(item.item_id)
                    st.session_state[confirm_key] = False
                    st.success("Report deleted successfully!")
                    st.rerun()

                if ccol2.button(
                    "❌ Cancel",
                    key=f"cancel_delete_{item.item_id}",
                ):
                    st.session_state[confirm_key] = False
                    st.rerun()
