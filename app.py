import os

import streamlit as st
from dotenv import load_dotenv

from auth import AuthService
from clients import TMDBClient, Yes24Client
from library import Library
from models import Book, Guest, Movie, Series


load_dotenv()
st.set_page_config(page_title="미디어 컬렉션", page_icon="🎬", layout="wide")
auth = AuthService()
library = Library()


def apply_theme(dark_mode):
    if dark_mode:
        css = """
        :root {color-scheme:dark;--background-color:#101116;--secondary-background-color:#191a21;--text-color:#f4f4f6;}
        .stApp, [data-testid="stAppViewContainer"] {background:#101116 !important;color:#f4f4f6 !important;}
        .stApp * {color:#f4f4f6 !important;}
        [data-testid="stSidebar"] {background:#18191f !important;}
        [data-testid="stHeader"] {background:rgba(16,17,22,.92) !important;}
        [data-testid="stVerticalBlockBorderWrapper"] {background:#191a21 !important;border-color:#30313a !important;}
        input, textarea, [data-baseweb="select"] > div {background:#202129 !important;color:#f4f4f6 !important;}
        input::placeholder, textarea::placeholder {color:#b9beca !important;opacity:1 !important;}
        [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {color:#c3c7d0 !important;}
        button {color:#f4f4f6 !important;}
        """
    else:
        css = """
        :root {color-scheme:light;--background-color:#f5f6f8;--secondary-background-color:#ffffff;--text-color:#202127;}
        .stApp, [data-testid="stAppViewContainer"] {background:#f5f6f8 !important;color:#202127 !important;}
        .stApp * {color:#202127 !important;}
        [data-testid="stSidebar"] {background:#ffffff !important;}
        [data-testid="stHeader"] {background:rgba(245,246,248,.94) !important;}
        [data-testid="stVerticalBlockBorderWrapper"] {background:#ffffff !important;border-color:#dfe1e6 !important;}
        input, textarea, [data-baseweb="select"] > div {background:#ffffff !important;color:#202127 !important;}
        input::placeholder, textarea::placeholder {color:#737780 !important;opacity:1 !important;}
        [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {color:#626670 !important;}
        button {color:#202127 !important;}
        """
    st.html(f"<style>{css}</style>")


def login_screen():
    st.title("🎬 미디어 컬렉션")
    st.caption("로그인하거나 게스트로 둘러보세요.")
    login_tab, signup_tab = st.tabs(["로그인", "회원가입"])

    with login_tab:
        with st.form("login_form"):
            username = st.text_input("아이디")
            password = st.text_input("비밀번호", type="password")
            submitted = st.form_submit_button("로그인", use_container_width=True)
        if submitted:
            user = auth.login(username, password)
            if user:
                st.session_state.current_user = user
                st.rerun()
            else:
                st.error("아이디 또는 비밀번호를 확인해 주세요.")

    with signup_tab:
        with st.form("signup_form"):
            new_username = st.text_input("아이디", key="signup_username")
            email = st.text_input("이메일", key="signup_email")
            new_password = st.text_input("비밀번호 (6자 이상)", type="password", key="signup_password")
            confirm_password = st.text_input("비밀번호 확인", type="password")
            submitted = st.form_submit_button("회원가입", use_container_width=True)
        if submitted:
            if new_password != confirm_password:
                st.error("비밀번호가 서로 다릅니다.")
            else:
                success, message, user = auth.register(new_username, email, new_password)
                if success:
                    st.session_state.current_user = user
                    st.rerun()
                else:
                    st.error(message)

    st.divider()
    if st.button("게스트로 둘러보기", use_container_width=True):
        st.session_state.current_user = Guest()
        st.rerun()


def login_or_signup():
    login_screen()


def media_from_record(item):
    media_type = item.get("media_type", "")
    title = item.get("title", "제목 없음")
    common = {
        "title": title,
        "overview": item.get("overview", ""),
        "poster_url": item.get("poster_url", ""),
        "media_id": item.get("media_id", ""),
        "site_rating": item.get("site_rating"),
        "rating_count": item.get("rating_count"),
        "genres": item.get("genres", []),
    }
    if media_type == "movie":
        return Movie(**common)
    if media_type == "series":
        return Series(**common)
    if media_type == "book":
        return Book(
            **common,
            author=item.get("author", ""),
            publisher=item.get("publisher", ""),
            isbn=item.get("isbn", ""),
            external_url=item.get("external_url", ""),
        )
    return None


def unique_media(*groups):
    found = {}
    for group in groups:
        for media in group:
            key = (media.__class__.__name__.lower(), str(media.media_id))
            found.setdefault(key, media)
    return list(found.values())


def site_rating_label(media):
    source = "YES24" if isinstance(media, Book) else "TMDB"
    if media.site_rating is None:
        return f"{source} 평점 정보 없음"
    return f"{source} ★ {media.site_rating:.1f}/10"


def show_card(media, section, index):
    media_key = f"{media.__class__.__name__.lower()}_{media.media_id or media.title}_{index}"
    with st.container(width=180, border=True):
        if media.poster_url:
            st.image(media.poster_url, width=160)
        else:
            st.markdown("포스터 없음")
        st.markdown(f"**{media.title}**")
        st.caption(site_rating_label(media))
        if st.button("상세 보기", key=f"detail_{section}_{media_key}", width="stretch"):
            st.session_state.selected_media = media
            st.rerun()


def show_rail(label, items, section, empty_message="아직 표시할 작품이 없습니다."):
    left, right = st.columns([1, 5], gap="medium", vertical_alignment="top")
    with left:
        st.markdown(f"#### {label}")
        st.caption("드래그해서 더 보기 →")
    with right:
        if not items:
            st.info(empty_message)
            return
        with st.container(horizontal=True, wrap=False, key=f"rail-{section}"):
            for index, item in enumerate(items[:20]):
                show_card(item, section, index)


def enable_drag_scrolling():
    st.html("""
    <script>
    document.querySelectorAll('[class*="st-key-rail-"]').forEach((wrapper) => {
      if (wrapper.dataset.dragScrollReady) return;
      wrapper.dataset.dragScrollReady = "true";
      wrapper.style.userSelect = "none";
      wrapper.style.webkitUserSelect = "none";
      wrapper.querySelectorAll("img").forEach((image) => {
        image.draggable = false;
        image.style.webkitUserDrag = "none";
      });

      const findScroller = () => {
        const candidates = [wrapper, ...wrapper.querySelectorAll("*")]
          .filter((element) => element.scrollWidth > element.clientWidth + 2);
        return candidates.find((element) => {
          const overflowX = getComputedStyle(element).overflowX;
          return overflowX === "auto" || overflowX === "scroll";
        }) || candidates[0] || wrapper;
      };

      const scrollElement = findScroller();
      scrollElement.style.cursor = "grab";
      let dragging = false;
      let startX = 0;
      let startScroll = 0;
      wrapper.addEventListener("pointerdown", (event) => {
        if (event.pointerType !== "mouse" || event.button !== 0) return;
        if (event.target.closest("button, a, input, textarea")) return;
        event.preventDefault();
        dragging = true;
        startX = event.clientX;
        startScroll = scrollElement.scrollLeft;
        scrollElement.style.cursor = "grabbing";
        wrapper.setPointerCapture(event.pointerId);
      });
      wrapper.addEventListener("pointermove", (event) => {
        if (!dragging) return;
        event.preventDefault();
        scrollElement.scrollLeft = startScroll - (event.clientX - startX);
      });
      const stopDragging = () => {
        dragging = false;
        scrollElement.style.cursor = "grab";
      };
      wrapper.addEventListener("pointerup", stopDragging);
      wrapper.addEventListener("pointercancel", stopDragging);
    });
    </script>
    """, unsafe_allow_javascript=True)


def show_detail(media, user):
    if st.button("← 목록으로"):
        st.session_state.selected_media = None
        st.rerun()

    st.header(media.title)
    poster_col, detail_col = st.columns([1, 3])
    with poster_col:
        if media.poster_url:
            st.image(media.poster_url, width=280)
    with detail_col:
        st.markdown(f"**{site_rating_label(media)}**")
        if media.rating_count:
            st.caption(f"평가 {media.rating_count:,}개")
        st.write(media.summary())
        if media.external_url:
            st.link_button("YES24 상품 페이지 열기", media.external_url)

        if user.can_rate():
            st.divider()
            st.subheader("내 평점")
            rating_key = f"{media.__class__.__name__.lower()}:{media.media_id}"
            saved_rating = library.get_user_data(user.username).get("ratings", {}).get(rating_key, {})
            rating = st.select_slider(
                "1점부터 5점까지 선택하세요",
                options=[1, 2, 3, 4, 5],
                value=saved_rating.get("rating", 5),
                key=f"detail_rating_{rating_key}",
            )
            if st.button("내 평점 저장", key=f"detail_save_{rating_key}"):
                library.set_rating(user.username, media, rating)
                st.success("평점을 저장했어요.")
            if st.button("찜하기", key=f"detail_favorite_{rating_key}"):
                library.add_favorite(user.username, media)
                st.success("찜 목록에 저장했어요.")
        else:
            st.info("회원으로 로그인하면 이 작품에 평점을 남기고 찜할 수 있어요.")


def show_activity(user):
    st.header("내 활동")
    activity = library.get_user_data(user.username)
    st.subheader("찜 목록")
    favorites = activity.get("favorites", [])
    if favorites:
        for item in favorites:
            st.write(f"**{item.get('title', '제목 없음')}** · {item.get('media_type', '')}")
    else:
        st.caption("아직 찜한 작품이 없습니다.")
    st.subheader("내 평점")
    ratings = activity.get("ratings", {})
    if ratings:
        for item in ratings.values():
            st.write(f"**{item.get('title', '제목 없음')}** · {item.get('rating', '-')}점")
    else:
        st.caption("아직 저장한 평점이 없습니다.")


def get_catalog_data(category, tmdb, yes24):
    if category == "영화":
        return {
            "type": "movie",
            "monthly": tmdb.get_movies_this_month(),
            "trending": tmdb.get_trending_movies(),
            "popular": tmdb.get_popular("movie"),
        }
    if category == "드라마":
        return {
            "type": "series",
            "monthly": tmdb.get_series_this_month(),
            "trending": tmdb.get_trending_series(),
            "popular": tmdb.get_popular("tv"),
        }
    return {
        "type": "book",
        "monthly": yes24.get_monthly_bestsellers(),
        "trending": yes24.get_trending_books(),
        "popular": yes24.get_popular(),
    }


def show_category_page(category, user, tmdb, yes24, tmdb_key, yes24_key, query):
    st.title(category)
    if category in ("영화", "드라마") and not tmdb_key:
        st.info("TMDB_API_KEY를 설정하면 목록을 불러옵니다.")
        return
    if category == "책" and not yes24_key:
        st.info("YES24_API_KEY를 설정하면 목록을 불러옵니다.")
        return

    try:
        if query:
            if category == "책":
                search_results = yes24.search(query)
            else:
                results = tmdb.search(query)
                expected_class = Movie if category == "영화" else Series
                search_results = [item for item in results if isinstance(item, expected_class)]
            show_rail(f"{category} 검색 결과", search_results, f"search-{category}")
            enable_drag_scrolling()
            return

        catalog = get_catalog_data(category, tmdb, yes24)
    except Exception as error:
        st.error(f"{category} 목록을 불러오지 못했어요: {error}")
        return

    media_type = catalog["type"]
    candidates = unique_media(catalog["monthly"], catalog["trending"], catalog["popular"])
    personal = library.get_recommendations(user.username, media_type, candidates)

    if personal:
        show_rail("당신을 위한 추천", personal, f"{media_type}-for-you")
    else:
        st.info("상세 보기에서 작품에 4점 이상 평점을 남기면 취향에 맞춘 추천이 시작돼요.")
        show_rail(
            "당신을 위한 추천",
            catalog["popular"][:8],
            f"{media_type}-starter",
            "작품을 평가하면 이 자리에 맞춤 추천이 표시됩니다.",
        )

    show_rail(f"이달의 {category}", catalog["monthly"], f"{media_type}-monthly")
    show_rail("최근 급상승", catalog["trending"], f"{media_type}-trending")
    show_rail(f"인기 {category}", catalog["popular"], f"{media_type}-popular")

    similar_records = library.get_similar_member_items(user.username, media_type)
    similar_media = [media_from_record(item) for item in similar_records]
    similar_media = [item for item in similar_media if item is not None]
    show_rail(
        "회원님과 비슷한 취향을 가지신 분이 보신 다른 작품",
        similar_media,
        f"{media_type}-similar",
        "회원들의 평점이 쌓이면 비슷한 취향의 작품을 보여드릴게요.",
    )
    enable_drag_scrolling()


if "current_user" not in st.session_state:
    st.session_state.current_user = None
if "selected_media" not in st.session_state:
    st.session_state.selected_media = None
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True

if st.session_state.current_user is None:
    login_or_signup()
    st.stop()

user = st.session_state.current_user
with st.sidebar:
    st.write(f"사용자: **{user.username}**")
    if not user.can_favorite():
        st.caption("게스트 모드 · 찜과 평점은 로그인 후 이용 가능")
    page = st.radio("메뉴", ["메인", "내 활동"])
    if st.button("로그아웃"):
        st.session_state.current_user = None
        st.session_state.selected_media = None
        st.rerun()

search_col, theme_col = st.columns([5, 1], vertical_alignment="bottom")
with search_col:
    query = st.text_input(
        "통합 검색",
        placeholder="영화, 드라마, 책 제목을 검색하세요",
        label_visibility="collapsed",
    )
with theme_col:
    st.toggle("다크 모드", key="dark_mode")
apply_theme(st.session_state.dark_mode)

if st.session_state.selected_media is not None:
    show_detail(st.session_state.selected_media, user)
    st.stop()

tmdb_key = os.getenv("TMDB_API_KEY", "")
yes24_key = os.getenv("YES24_API_KEY", "")
tmdb = TMDBClient(tmdb_key)
yes24 = Yes24Client(yes24_key)

if page == "내 활동":
    show_activity(user)
else:
    category = st.segmented_control(
        "콘텐츠 종류",
        ["영화", "드라마", "책"],
        default="영화",
        label_visibility="collapsed",
        key="content_category",
    )
    show_category_page(category, user, tmdb, yes24, tmdb_key, yes24_key, query)

