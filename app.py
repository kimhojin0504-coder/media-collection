import os

import streamlit as st
from dotenv import load_dotenv

from auth import AuthService
from clients import TMDBClient, Yes24Client
from library import Library
from models import Guest


load_dotenv()
st.set_page_config(page_title="미디어 컬렉션", page_icon="🎬", layout="wide")
auth = AuthService()
library = Library()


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


def site_rating_label(media):
    source = "YES24" if media.__class__.__name__ == "Book" else "TMDB"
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


def show_rail(label, items, section):
    left, right = st.columns([1, 5], gap="medium", vertical_alignment="top")
    with left:
        st.markdown(f"#### {label}")
        st.caption("드래그해서 더 보기 →")
    with right:
        if not items:
            st.caption("표시할 작품이 없습니다.")
            return
        with st.container(horizontal=True, wrap=False, key=f"rail-{section}"):
            for index, item in enumerate(items[:20]):
                show_card(item, section, index)


def enable_drag_scrolling():
    st.html("""
    <script>
    document.querySelectorAll('[class*="st-key-rail-"]').forEach((wrapper) => {
      const rail = wrapper.querySelector('[data-testid="stHorizontalBlock"]') || wrapper;
      if (rail.dataset.dragScrollReady) return;
      rail.dataset.dragScrollReady = "true";
      rail.style.cursor = "grab";
      let dragging = false;
      let startX = 0;
      let startScroll = 0;
      rail.addEventListener("pointerdown", (event) => {
        if (event.pointerType !== "mouse" || event.button !== 0) return;
        if (event.target.closest("button, a, input, textarea")) return;
        dragging = true;
        startX = event.clientX;
        startScroll = rail.scrollLeft;
        rail.style.cursor = "grabbing";
        rail.setPointerCapture(event.pointerId);
      });
      rail.addEventListener("pointermove", (event) => {
        if (!dragging) return;
        event.preventDefault();
        rail.scrollLeft = startScroll - (event.clientX - startX);
      });
      const stopDragging = () => {
        dragging = false;
        rail.style.cursor = "grab";
      };
      rail.addEventListener("pointerup", stopDragging);
      rail.addEventListener("pointercancel", stopDragging);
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


def show_recent_and_popular_rows(tmdb, yes24, tmdb_key, yes24_key):
    st.header("영화")
    if tmdb_key:
        try:
            show_rail("최근 개봉 영화", tmdb.get_recent_movies(), "movies-recent")
        except Exception as error:
            st.error(f"최근 영화 목록 오류: {error}")
        try:
            show_rail("인기 영화", tmdb.get_popular("movie"), "movies-popular")
        except Exception as error:
            st.error(f"인기 영화 목록 오류: {error}")
    else:
        st.info("TMDB_API_KEY를 설정하면 영화 목록을 불러옵니다.")

    st.header("드라마")
    if tmdb_key:
        try:
            show_rail("최근 공개 드라마", tmdb.get_recent_series(), "series-recent")
        except Exception as error:
            st.error(f"최근 드라마 목록 오류: {error}")
        try:
            show_rail("인기 드라마", tmdb.get_popular("tv"), "series-popular")
        except Exception as error:
            st.error(f"인기 드라마 목록 오류: {error}")
    else:
        st.info("TMDB_API_KEY를 설정하면 드라마 목록을 불러옵니다.")

    st.header("도서")
    if yes24_key:
        try:
            show_rail("신간 도서", yes24.get_new_releases(), "books-recent")
        except Exception as error:
            st.error(f"신간 도서 목록 오류: {error}")
        try:
            show_rail("베스트셀러", yes24.get_popular(), "books-popular")
        except Exception as error:
            st.error(f"베스트셀러 목록 오류: {error}")
    else:
        st.info("YES24_API_KEY를 설정하면 도서 목록을 불러옵니다.")


if "current_user" not in st.session_state:
    st.session_state.current_user = None
if "selected_media" not in st.session_state:
    st.session_state.selected_media = None

if st.session_state.current_user is None:
    login_screen()
    st.stop()

user = st.session_state.current_user
st.title("🎬 미디어 컬렉션")
st.caption("내 취향에 맞는 영화·드라마·책을 찾아보세요.")
tmdb_key = os.getenv("TMDB_API_KEY", "")
yes24_key = os.getenv("YES24_API_KEY", "")
tmdb = TMDBClient(tmdb_key)
yes24 = Yes24Client(yes24_key)

with st.sidebar:
    st.write(f"사용자: **{user.username}**")
    if not user.can_favorite():
        st.caption("게스트 모드 · 찜과 평점은 로그인 후 이용 가능")
    page = st.radio("메뉴", ["메인", "내 활동"])
    if st.button("로그아웃"):
        st.session_state.current_user = None
        st.session_state.selected_media = None
        st.rerun()

if st.session_state.selected_media is not None:
    show_detail(st.session_state.selected_media, user)
    st.stop()

if page == "내 활동":
    if user.can_favorite():
        show_activity(user)
    else:
        st.header("내 활동")
        st.info("찜 목록과 평점을 보려면 로그인해 주세요.")
else:
    query = st.text_input("통합 검색", placeholder="영화, 드라마, 도서 제목을 검색하세요")
    if query:
        st.subheader(f"'{query}' 검색 결과")
        if tmdb_key:
            try:
                tmdb_results = tmdb.search(query)
                movies = [item for item in tmdb_results if item.__class__.__name__ == "Movie"]
                series = [item for item in tmdb_results if item.__class__.__name__ == "Series"]
                show_rail("영화 검색 결과", movies, "search-movies")
                show_rail("드라마 검색 결과", series, "search-series")
            except Exception as error:
                st.error(f"TMDB 검색 중 오류: {error}")
        if yes24_key:
            try:
                show_rail("도서 검색 결과", yes24.search(query), "search-books")
            except Exception as error:
                st.error(f"YES24 검색 중 오류: {error}")
    else:
        show_recent_and_popular_rows(tmdb, yes24, tmdb_key, yes24_key)
    enable_drag_scrolling()
