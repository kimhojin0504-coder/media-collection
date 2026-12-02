import html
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
        .stApp :is(h1,h2,h3,h4,h5,h6,p,li,label,summary), .stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stMarkdownContainer"] * {color:#f4f4f6 !important;}
        .stApp button:not([role="switch"]), .stApp button:not([role="switch"]) * {background-color:#292b35 !important;color:#f4f4f6 !important;border-color:#484b58 !important;}
        [data-testid="stHeader"] {background:rgba(16,17,22,.92) !important;}
        .stAppHeader, .stAppToolbar, [data-testid="stHeader"], [data-testid="stToolbar"] {opacity:1 !important;}
        .stAppHeader button, .stAppToolbar button, [data-testid="stHeader"] button, [data-testid="stToolbar"] button, #MainMenu button {color:#ffffff !important;opacity:1 !important;}
        .stAppHeader svg, .stAppToolbar svg, [data-testid="stHeader"] svg, [data-testid="stToolbar"] svg, #MainMenu svg {color:#ffffff !important;opacity:1 !important;filter:none !important;}
        .stAppHeader svg *, .stAppToolbar svg *, [data-testid="stHeader"] svg *, [data-testid="stToolbar"] svg *, #MainMenu svg * {opacity:1 !important;}
        .stAppHeader span, .stAppToolbar span, [data-testid="stHeader"] span, [data-testid="stToolbar"] span, #MainMenu span {color:#ffffff !important;opacity:1 !important;}
        [data-testid="stVerticalBlockBorderWrapper"] {background:#191a21 !important;border-color:#30313a !important;}
        [data-testid="stAlert"], [data-testid="stAlert"] *, [role="alert"], [role="alert"] *, [data-baseweb="notification"], [data-baseweb="notification"] * {background-color:#202b3b !important;color:#f4f4f6 !important;border-color:#35465d !important;}
        .stApp [data-testid="stAlert"] [data-testid="stMarkdownContainer"] * {color:#f4f4f6 !important;}
        [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {color:#c3c7d0 !important;}
        input, textarea, [data-baseweb="select"] > div, [data-testid="stTextInput"] input {background:#202129 !important;color:#f4f4f6 !important;}
        input::placeholder, textarea::placeholder {color:#b9beca !important;opacity:1 !important;}
        [data-testid="stButton"] button, [data-testid="stFormSubmitButton"] button, [data-testid="stLinkButton"] a {background:#292b35 !important;color:#f4f4f6 !important;border:1px solid #484b58 !important;}
        [data-testid="stButton"] button:hover, [data-testid="stFormSubmitButton"] button:hover {background:#373a46 !important;border-color:#858997 !important;}
        [data-testid="stSegmentedControl"] button, [data-testid="stSegmentedControl"] [role="radio"] {background:#242630 !important;color:#e8eaf0 !important;border-color:#444752 !important;}
        [data-testid="stSegmentedControl"] button[aria-pressed="true"], [data-testid="stSegmentedControl"] [role="radio"][aria-checked="true"] {background:#c9364d !important;color:#fff !important;border-color:#c9364d !important;}
        .stApp [data-testid="stSegmentedControl"] *, .stApp [role="radiogroup"] * {background-color:#242630 !important;color:#f4f4f6 !important;border-color:#444752 !important;}
        .stApp [data-testid="stSegmentedControl"] [aria-checked="true"], .stApp [data-testid="stSegmentedControl"] [aria-pressed="true"], .stApp [role="radiogroup"] [aria-checked="true"], .stApp [role="radiogroup"] [aria-pressed="true"] {background-color:#c9364d !important;color:#fff !important;}
        .stApp [data-testid="stSegmentedControl"] [aria-checked="true"] *, .stApp [data-testid="stSegmentedControl"] [aria-pressed="true"] *, .stApp [role="radiogroup"] [aria-checked="true"] *, .stApp [role="radiogroup"] [aria-pressed="true"] * {background-color:transparent !important;color:#fff !important;}
        .media-card-title {color:#f4f4f6 !important;}
        .detail-hero {color:#fff !important;}
        .stApp [data-testid="stMarkdownContainer"] .detail-hero * {color:#fff !important;}
        [class*="st-key-rail-"] [data-testid="stHorizontalBlock"] {cursor:grab;}
        [class*="st-key-card-"] [data-testid="stImage"] img {width:100% !important;height:270px !important;object-fit:cover !important;border-radius:10px;user-select:none;-webkit-user-drag:none;}
        .media-card-title {height:3.1em;line-height:1.5em;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;font-weight:700;}
        .media-card-poster-placeholder {height:270px;display:flex;align-items:center;justify-content:center;border-radius:10px;background:#292b35;color:#c3c7d0 !important;}
        """
    else:
        css = """
        :root {color-scheme:light;--background-color:#f5f6f8;--secondary-background-color:#ffffff;--text-color:#202127;}
        .stApp, [data-testid="stAppViewContainer"] {background:#f5f6f8 !important;color:#202127 !important;}
        .stApp * {color:#202127 !important;}
        .stApp :is(h1,h2,h3,h4,h5,h6,p,li,label,summary), .stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stMarkdownContainer"] * {color:#202127 !important;}
        .stApp button:not([role="switch"]), .stApp button:not([role="switch"]) * {background-color:#ffffff !important;color:#202127 !important;border-color:#d5d7dc !important;}
        [data-testid="stHeader"] {background:rgba(245,246,248,.94) !important;}
        .stAppHeader, .stAppToolbar, [data-testid="stHeader"], [data-testid="stToolbar"] {opacity:1 !important;}
        .stAppHeader button, .stAppToolbar button, [data-testid="stHeader"] button, [data-testid="stToolbar"] button, #MainMenu button {color:#202127 !important;opacity:1 !important;}
        .stAppHeader svg, .stAppToolbar svg, [data-testid="stHeader"] svg, [data-testid="stToolbar"] svg, #MainMenu svg {color:#202127 !important;opacity:1 !important;filter:none !important;}
        .stAppHeader svg *, .stAppToolbar svg *, [data-testid="stHeader"] svg *, [data-testid="stToolbar"] svg *, #MainMenu svg * {opacity:1 !important;}
        .stAppHeader span, .stAppToolbar span, [data-testid="stHeader"] span, [data-testid="stToolbar"] span, #MainMenu span {color:#202127 !important;opacity:1 !important;}
        [data-testid="stVerticalBlockBorderWrapper"] {background:#ffffff !important;border-color:#dfe1e6 !important;}
        [data-testid="stAlert"], [data-testid="stAlert"] *, [role="alert"], [role="alert"] *, [data-baseweb="notification"], [data-baseweb="notification"] * {background-color:#eaf3ff !important;color:#202127 !important;border-color:#d7e8ff !important;}
        .stApp [data-testid="stAlert"] [data-testid="stMarkdownContainer"] * {color:#202127 !important;}
        input, textarea, [data-baseweb="select"] > div {background:#ffffff !important;color:#202127 !important;}
        input::placeholder, textarea::placeholder {color:#737780 !important;opacity:1 !important;}
        [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {color:#626670 !important;}
        [data-testid="stButton"] button, [data-testid="stFormSubmitButton"] button, [data-testid="stLinkButton"] a {background:#ffffff !important;color:#202127 !important;border:1px solid #d5d7dc !important;}
        [data-testid="stSegmentedControl"] button, [data-testid="stSegmentedControl"] [role="radio"] {background:#ffffff !important;color:#202127 !important;border-color:#d5d7dc !important;}
        [data-testid="stSegmentedControl"] button[aria-pressed="true"], [data-testid="stSegmentedControl"] [role="radio"][aria-checked="true"] {background:#c9364d !important;color:#ffffff !important;border-color:#c9364d !important;}
        .stApp [data-testid="stSegmentedControl"] *, .stApp [role="radiogroup"] * {background-color:#ffffff !important;color:#202127 !important;border-color:#d5d7dc !important;}
        .stApp [data-testid="stSegmentedControl"] [aria-checked="true"], .stApp [data-testid="stSegmentedControl"] [aria-pressed="true"], .stApp [role="radiogroup"] [aria-checked="true"], .stApp [role="radiogroup"] [aria-pressed="true"] {background-color:#c9364d !important;color:#fff !important;}
        .stApp [data-testid="stSegmentedControl"] [aria-checked="true"] *, .stApp [data-testid="stSegmentedControl"] [aria-pressed="true"] *, .stApp [role="radiogroup"] [aria-checked="true"] *, .stApp [role="radiogroup"] [aria-pressed="true"] * {background-color:transparent !important;color:#fff !important;}
        .media-card-title {color:#202127 !important;}
        .detail-hero {color:#fff !important;}
        .stApp [data-testid="stMarkdownContainer"] .detail-hero * {color:#fff !important;}
        [class*="st-key-rail-"] [data-testid="stHorizontalBlock"] {cursor:grab;}
        [class*="st-key-card-"] [data-testid="stImage"] img {width:100% !important;height:270px !important;object-fit:cover !important;border-radius:10px;user-select:none;-webkit-user-drag:none;}
        .media-card-title {height:3.1em;line-height:1.5em;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;font-weight:700;}
        .media-card-poster-placeholder {height:270px;display:flex;align-items:center;justify-content:center;border-radius:10px;background:#eceef2;color:#626670 !important;}
        """
    # Put the stylesheet in the app document so the Streamlit header toolbar
    # (which sits outside .stApp) receives the same light/dark colors.
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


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
        "backdrop_url": item.get("backdrop_url", ""),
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


def media_genre_names(media):
    if isinstance(media, Book):
        return ", ".join(map(str, media.genres)) or "정보 없음"
    genre_names = {
        28: "액션", 12: "모험", 16: "애니메이션", 35: "코미디", 80: "범죄",
        99: "다큐멘터리", 18: "드라마", 10751: "가족", 14: "판타지",
        36: "역사", 27: "공포", 10402: "음악", 9648: "미스터리",
        10749: "로맨스", 878: "SF", 10770: "TV 영화", 53: "스릴러",
        10752: "전쟁", 37: "서부", 10759: "액션·모험", 10762: "어린이",
        10763: "뉴스", 10764: "리얼리티", 10765: "SF·판타지", 10766: "연속극",
        10767: "토크", 10768: "전쟁·정치",
    }
    names = [genre_names.get(int(genre), "") for genre in media.genres]
    return ", ".join(name for name in names if name) or "정보 없음"


def show_card(media, section, index):
    media_key = f"{media.__class__.__name__.lower()}_{media.media_id or media.title}_{index}"
    safe_key = "".join(char if char.isalnum() or char in "-_" else "-" for char in f"{section}-{media_key}")
    with st.container(width=210, height=470, border=True, key=f"card-{safe_key}"):
        if media.poster_url:
            st.image(media.poster_url, width=180)
        else:
            st.markdown("<div class='media-card-poster-placeholder'>포스터 없음</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='media-card-title'>{html.escape(media.title)}</div>", unsafe_allow_html=True)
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
    (() => {
      if (window.__mediaRailDragInstalled) return;
      window.__mediaRailDragInstalled = true;
      const selector = '[class*="st-key-rail-"]';
      const install = () => document.querySelectorAll(selector).forEach((wrapper) => {
        const overflowing = [wrapper, ...wrapper.querySelectorAll("*")]
          .filter((element) => element.scrollWidth > element.clientWidth + 4);
        const scrollable = overflowing.filter((element) => {
          const overflow = getComputedStyle(element).overflowX;
          return overflow === "auto" || overflow === "scroll";
        });
        const scroller = scrollable.find((element) => element.dataset.testid === "stHorizontalBlock")
          || scrollable.find((element) => element.dataset.testid === "stHorizontal")
          || scrollable.find((element) => element.clientHeight > 180)
          || overflowing.find((element) => element.dataset.testid === "stHorizontalBlock")
          || wrapper;
        if (scroller.scrollWidth > scroller.clientWidth + 4) scroller.style.overflowX = "auto";
        scroller.style.overscrollBehaviorX = "contain";
        if (scroller.dataset.dragScrollReady) return;
        scroller.dataset.dragScrollReady = "true";
        scroller.style.cursor = "grab";
        scroller.style.userSelect = "none";
        scroller.style.webkitUserSelect = "none";
        scroller.querySelectorAll("img").forEach((image) => { image.draggable = false; });
        let downX = 0, startLeft = 0, dragging = false;
        scroller.addEventListener("pointerdown", (event) => {
          if (event.pointerType !== "mouse" || event.button !== 0) return;
          if (event.target.closest("button, a, input, textarea, select, [role='button']")) return;
          dragging = true;
          downX = event.clientX;
          startLeft = scroller.scrollLeft;
          scroller.style.cursor = "grabbing";
          scroller.setPointerCapture(event.pointerId);
          event.preventDefault();
        });
        scroller.addEventListener("pointermove", (event) => {
          if (!dragging) return;
          if (Math.abs(event.clientX - downX) > 3) event.preventDefault();
          scroller.scrollLeft = startLeft - (event.clientX - downX);
        });
        const stop = () => { dragging = false; scroller.style.cursor = "grab"; };
        scroller.addEventListener("pointerup", stop);
        scroller.addEventListener("pointercancel", stop);
        scroller.addEventListener("lostpointercapture", stop);
      });
      document.addEventListener("dragstart", (event) => {
        if (event.target.closest(selector)) event.preventDefault();
      }, true);
      document.addEventListener("selectstart", (event) => {
        if (event.target.closest(selector)) event.preventDefault();
      }, true);
      install();
      new MutationObserver(install).observe(document.body, {childList:true, subtree:true});
    })();
    </script>
    """, unsafe_allow_javascript=True)


def show_detail(media, user):
    if st.button("← 목록으로"):
        st.session_state.selected_media = None
        st.rerun()

    title = html.escape(media.title)
    backdrop = html.escape(media.backdrop_url or media.poster_url, quote=True)
    summary = html.escape(media.overview or "작품 소개가 아직 등록되지 않았습니다.")
    media_label = "영화" if isinstance(media, Movie) else "드라마" if isinstance(media, Series) else "도서"
    rating_meta = site_rating_label(media)
    if media.rating_count:
        rating_meta += f" · 평가 {media.rating_count:,}개"
    st.markdown(
        f"""<section class="detail-hero" style="background-image:linear-gradient(90deg,rgba(8,9,12,.97) 0%,rgba(8,9,12,.82) 44%,rgba(8,9,12,.18) 100%),linear-gradient(0deg,rgba(8,9,12,.72),transparent 55%),url('{backdrop}');">
        <div class="detail-hero-content"><span class="detail-kicker">{media_label} · 작품 정보</span><h1>{title}</h1>
        <p class="detail-rating">{html.escape(rating_meta)}</p>
        <p class="detail-overview">{summary}</p></div></section>""",
        unsafe_allow_html=True,
    )
    st.html("""<style>
    .detail-hero{min-height:390px;border-radius:18px;background-size:cover;background-position:center 30%;display:flex;align-items:flex-end;margin:8px 0 28px;padding:38px 44px;box-sizing:border-box}
    .detail-hero-content{max-width:680px}.detail-kicker{font-size:.9rem;letter-spacing:.12em;text-transform:uppercase;opacity:.88}
    .detail-hero h1{font-size:clamp(2rem,5vw,3.8rem);line-height:1.05;margin:.6rem 0 1rem;font-weight:800}
    .detail-rating{font-weight:700;margin:.5rem 0}.detail-overview{font-size:1rem;line-height:1.75;display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}
    </style>""")
    action_col = st.columns([1, 3], vertical_alignment="center")[0]
    rating_key = f"{media.__class__.__name__.lower()}:{media.media_id}"
    if user.can_favorite():
        with action_col:
            if st.button("♡ 찜하기", key=f"detail_favorite_{rating_key}", width="stretch"):
                library.add_favorite(user.username, media)
                st.success("찜 목록에 저장했어요.")
        if user.can_rate():
            activity = library.get_user_data(user.username)
            saved_rating = activity.get("ratings", {}).get(rating_key, {})
            st.subheader("이 작품은 어땠나요?")
            rating_col, save_col = st.columns([3, 1], vertical_alignment="bottom")
            with rating_col:
                rating = st.select_slider("내 평점", options=[1, 2, 3, 4, 5], value=saved_rating.get("rating", 5), key=f"detail_rating_{rating_key}")
            with save_col:
                if st.button("평점 저장", key=f"detail_save_{rating_key}", width="stretch"):
                    library.set_rating(user.username, media, rating)
                    st.success("평점을 저장했어요.")
    else:
        st.info("회원으로 로그인하면 이 작품을 찜하고 평점을 남길 수 있어요.")

    st.divider()
    st.subheader("감상평")
    comments = library.get_comments(media)
    if user.can_rate():
        with st.form(f"comment_form_{rating_key}", clear_on_submit=True):
            comment_text = st.text_area(
                "이 작품에 대한 생각을 남겨보세요",
                max_chars=500,
                placeholder="스포일러가 포함된 내용은 표시해 주세요.",
                key=f"comment_text_{rating_key}",
            )
            comment_submitted = st.form_submit_button("감상평 등록", width="stretch")
        if comment_submitted:
            if not comment_text.strip():
                st.error("감상평을 입력해 주세요.")
            else:
                library.add_comment(user.username, media, comment_text)
                st.rerun()
    else:
        st.info("로그인하면 작품에 감상평을 남길 수 있어요.")

    if comments:
        for comment in comments:
            with st.container(border=True):
                st.markdown(f"**{html.escape(comment['username'])}** · {html.escape(comment.get('created_at', ''))}")
                safe_text = html.escape(comment.get("text", "")).replace("\n", "<br>")
                st.markdown(safe_text, unsafe_allow_html=True)
    else:
        st.caption("아직 등록된 감상평이 없습니다. 첫 감상평을 남겨보세요.")

    st.subheader("작품 정보")
    detail_col, genre_col = st.columns([2, 1])
    with detail_col:
        st.write(media.summary())
    with genre_col:
        st.markdown(f"**장르 / 분류**  \n{media_genre_names(media)}")
        if media.external_url:
            st.link_button("YES24 상품 페이지 열기", media.external_url, width="stretch")


def show_activity(user):
    st.header("내 활동")
    st.button("← 메인 화면으로", key="activity_to_main", on_click=navigate_to_main, width="content")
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
    st.subheader("내 감상평")
    comments = activity.get("comments", [])
    if comments:
        media_labels = {"movie": "영화", "series": "드라마", "book": "책"}
        for comment in reversed(comments):
            title = html.escape(comment.get("title", "제목 없음"))
            kind = media_labels.get(comment.get("media_type", ""), "작품")
            created_at = html.escape(comment.get("created_at", ""))
            safe_text = html.escape(comment.get("text", "")).replace("\n", "<br>")
            with st.container(border=True):
                st.markdown(f"**{title}** · {kind} · {created_at}")
                st.markdown(safe_text, unsafe_allow_html=True)
    else:
        st.caption("아직 작성한 감상평이 없습니다.")


def navigate_to_main():
    st.session_state.app_page = "메인"
    st.session_state.selected_media = None


def clear_selected_media():
    st.session_state.selected_media = None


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
if "app_page" not in st.session_state:
    st.session_state.app_page = "메인"

if st.session_state.current_user is None:
    login_or_signup()
    st.stop()

user = st.session_state.current_user
search_col, theme_col, profile_col = st.columns([5, 1, 1], vertical_alignment="bottom")
with search_col:
    query = st.text_input(
        "통합 검색",
        placeholder="영화, 드라마, 책 제목을 검색하세요",
        label_visibility="collapsed",
    )
with theme_col:
    st.toggle("다크 모드", key="dark_mode")
with profile_col:
    with st.popover("👤 프로필", width="stretch"):
        st.markdown(f"**{user.username}**")
        if not user.can_favorite():
            st.caption("게스트 모드 · 찜과 평점은 로그인 후 이용 가능")
        st.radio(
            "페이지 이동",
            ["메인", "내 활동"],
            key="app_page",
            label_visibility="collapsed",
            on_change=clear_selected_media,
        )
        if st.button("로그아웃", width="stretch"):
            st.session_state.current_user = None
            st.session_state.selected_media = None
            st.session_state.app_page = "메인"
            st.rerun()
apply_theme(st.session_state.dark_mode)
page = st.session_state.app_page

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

