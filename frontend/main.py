from datetime import timedelta
from urllib.parse import urljoin

import flet as ft
import flet_video as ftv
import httpx

API_URL = "http://127.0.0.1:8000/api/videos/"
MEDIA_BASE_URL = "http://127.0.0.1:8000/"

BG = "#0F0F0F"
SIDEBAR = "#171717"
CARD = "#1C1C1C"
HOVER = "#292929"
WHITE = "#FFFFFF"
GRAY = "#AAAAAA"
RED = "#FF3333"

liked_videos = set()
subscribed_videos = set()
watch_history = []


def main(page: ft.Page):
    page.title = "NotYouTube"
    page.bgcolor = BG
    page.theme_mode = ft.ThemeMode.DARK
    page.window.width = 1250
    page.window.height = 850
    page.padding = 0
    page.scroll = ft.ScrollMode.AUTO

    videos = []
    selected_category = "All"
    content = ft.Column(spacing=20)

    search_box = ft.TextField(
        hint_text="Search videos...",
        prefix_icon=ft.Icons.SEARCH,
        bgcolor="#222222",
        color=WHITE,
        border={
            ft.ControlState.DEFAULT: ft.OutlineInputBorder(
                border_radius=30,
                side=ft.BorderSide(color="#333333"),
            ),
            ft.ControlState.FOCUSED: ft.OutlineInputBorder(
                border_radius=30,
                side=ft.BorderSide(color=RED),
            ),
        },
        height=45,
        expand=True,
        text_size=14,
    )

    def resolve_media_url(path):
        """Convert relative media paths into absolute URLs."""
        if not path:
            return ""
        return urljoin(MEDIA_BASE_URL, str(path))

    def make_thumbnail(video, width=300, height=169):
        thumbnail_url = resolve_media_url(
            video.get("thumbnail", "")
        )

        if thumbnail_url:
            return ft.Image(
                src=thumbnail_url,
                width=width,
                height=height,
                fit=ft.BoxFit.COVER,
                border_radius=12,
            )

        return ft.Container(
            width=width,
            height=height,
            bgcolor=HOVER,
            border_radius=12,
            alignment=ft.Alignment.CENTER,
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=8,
                controls=[
                    ft.Text("▶️", size=42, color=RED),
                    ft.Text(
                        "NOTYOUTUBE",
                        size=15,
                        color=WHITE,
                        weight=ft.FontWeight.BOLD,
                    ),
                ],
            ),
        )

    def make_video_card(video):
        title = video.get("title") or "Untitled"
        views = video.get("views", 0)

        return ft.Container(
            width=300,
            bgcolor=CARD,
            border_radius=14,
            padding=9,
            content=ft.Column(
                spacing=9,
                controls=[
                    ft.Container(
                        content=make_thumbnail(video),
                        border_radius=12,
                        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                    ),
                    ft.Text(
                        title,
                        color=WHITE,
                        size=16,
                        weight=ft.FontWeight.BOLD,
                        max_lines=2,
                    ),
                    ft.Row(
                        controls=[
                            ft.Icon(
                                ft.Icons.PLAY_ARROW,
                                color=GRAY,
                                size=15,
                            ),
                            ft.Text(
                                f"{views} views",
                                color=GRAY,
                                size=12,
                            ),
                        ],
                    ),
                    ft.Button(
                        "Watch video",
                        icon=ft.Icons.PLAY_ARROW,
                        bgcolor=RED,
                        color=WHITE,
                        on_click=lambda e, selected_video=video:
                            show_details(selected_video),
                    ),
                ],
            ),
        )

    def get_filtered_videos():
        query = (search_box.value or "").strip().lower()

        filtered = [
            video
            for video in videos
            if query in (video.get("title") or "").lower()
        ]

        if selected_category != "All":
            filtered = [
                video
                for video in filtered
                if (video.get("category") or "").lower()
                == selected_category.lower()
            ]

        return filtered

    def select_category(category):
        nonlocal selected_category
        selected_category = category
        show_home()

    def show_home():
        content.controls.clear()
        filtered = get_filtered_videos()

        content.controls.append(
            ft.Row(
                controls=[
                    ft.Text(
                        "Recommended videos",
                        color=WHITE,
                        size=25,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Container(expand=True),
                    ft.Text(
                        f"{len(filtered)} videos",
                        color=GRAY,
                        size=13,
                    ),
                ],
            )
        )

        categories = [
            "All",
            "Gaming",
            "Music",
            "Education",
        ]

        content.controls.append(
            ft.Row(
                wrap=True,
                spacing=8,
                controls=[
                    ft.Container(
                        bgcolor=(
                            RED if category == selected_category
                            else HOVER
                        ),
                        padding=10,
                        border_radius=20,
                        content=ft.Text(
                            category,
                            color=WHITE,
                            size=12,
                        ),
                        on_click=lambda e, value=category:
                            select_category(value),
                        ink=True,
                    )
                    for category in categories
                ],
            )
        )

        if not filtered:
            content.controls.append(
                ft.Container(
                    padding=40,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text(
                        "No videos found.",
                        color=GRAY,
                        size=17,
                    ),
                )
            )
        else:
            cards = [
                make_video_card(video)
                for video in filtered
            ]

            content.controls.append(
                ft.Row(
                    controls=cards,
                    wrap=True,
                    spacing=18,
                    run_spacing=20,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                )
            )

        page.update()

    def show_details(video):
        content.controls.clear()

        video_id = video.get("id")
        title = video.get("title") or "Untitled"
        views = video.get("views", 0)

        if video_id is not None:
            watch_history.insert(0, video_id)
            del watch_history[100:]

        content.controls.append(
            ft.Text(
                title,
                color=WHITE,
                size=27,
                weight=ft.FontWeight.BOLD,
            )
        )

        video_path = video.get("video_file")

        if video_path:
            video_url = resolve_media_url(video_path)

            player = ftv.Video(
                playlist=[
                    ftv.VideoMedia(video_url)
                ],
                autoplay=False,
                aspect_ratio=16 / 9,
                expand=True,
            )

            content.controls.append(
                ft.Container(
                    content=player,
                    width=900,
                    height=500,
                    bgcolor="#000000",
                    border_radius=14,
                    padding=5,
                )
            )

            seek_status = ft.Text(
                "Use the buttons to skip 15 seconds.",
                color=GRAY,
                size=12,
            )

            async def seek_by_15(seconds):
                try:
                    current_position = (
                        await player.get_current_position()
                    )
                    duration = await player.get_duration()

                    if (
                        current_position is None
                        or duration is None
                    ):
                        seek_status.value = (
                            "Video is not ready yet."
                        )
                        page.update()
                        return

                    def to_milliseconds(value):
                        if hasattr(value, "in_milliseconds"):
                            return int(value.in_milliseconds)

                        if hasattr(value, "total_seconds"):
                            return int(
                                value.total_seconds() * 1000
                            )

                        return int(value)

                    current_ms = to_milliseconds(
                        current_position
                    )
                    duration_ms = to_milliseconds(duration)

                    target_ms = max(
                        0,
                        min(
                            duration_ms,
                            current_ms + seconds * 1000,
                        ),
                    )

                    await player.seek(
                        ft.Duration(milliseconds=target_ms)
                    )

                    seek_status.value = (
                        f"Position: {target_ms // 1000}s / "
                        f"{duration_ms // 1000}s"
                    )

                except Exception as error:
                    seek_status.value = (
                        f"Could not seek: {error}"
                    )

                page.update()

            content.controls.append(
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=14,
                    controls=[
                        ft.Button(
                            "−15 seconds",
                            icon=ft.Icons.REPLAY_10,
                            bgcolor="#303030",
                            color=WHITE,
                            on_click=lambda e:
                                page.run_task(seek_by_15, -15),
                        ),
                        ft.Button(
                            "+15 seconds",
                            icon=ft.Icons.FORWARD_10,
                            bgcolor="#303030",
                            color=WHITE,
                            on_click=lambda e:
                                page.run_task(seek_by_15, 15),
                        ),
                    ],
                )
            )

            content.controls.append(seek_status)

        else:
            content.controls.append(
                ft.Text(
                    "No video file available.",
                    color=RED,
                )
            )

        content.controls.append(
            ft.Row(
                controls=[
                    ft.Text(
                        f"{views} views",
                        color=GRAY,
                        size=14,
                    ),
                ],
            )
        )

        like_button = ft.Button(
            "👍 Liked"
            if video_id in liked_videos
            else "👍 Like",
            bgcolor="#303030",
            color=WHITE,
        )

        def toggle_like(e):
            if video_id in liked_videos:
                liked_videos.remove(video_id)
                like_button.text = "👍 Like"
            else:
                liked_videos.add(video_id)
                like_button.text = "👍 Liked"

            page.update()

        like_button.on_click = toggle_like

        subscribe_button = ft.Button(
            "Subscribed"
            if video_id in subscribed_videos
            else "Subscribe",
            bgcolor=RED,
            color=WHITE,
        )

        def toggle_subscribe(e):
            if video_id in subscribed_videos:
                subscribed_videos.remove(video_id)
                subscribe_button.text = "Subscribe"
            else:
                subscribed_videos.add(video_id)
                subscribe_button.text = "Subscribed"

            page.update()

        subscribe_button.on_click = toggle_subscribe

        content.controls.append(
            ft.Row(
                controls=[
                    like_button,
                    subscribe_button,
                ],
                spacing=12,
                wrap=True,
            )
        )

        content.controls.append(
            ft.Container(
                padding=18,
                bgcolor=CARD,
                border_radius=12,
                content=ft.Column(
                    spacing=8,
                    controls=[
                        ft.Text(
                            "Video description",
                            color=WHITE,
                            weight=ft.FontWeight.BOLD,
                        ),
                        ft.Text(
                            video.get("description")
                            or "No description.",
                            color="#CCCCCC",
                            size=14,
                        ),
                    ],
                ),
            )
        )

        content.controls.append(
            ft.Button(
                "Back to home",
                icon=ft.Icons.ARROW_BACK,
                bgcolor="#303030",
                color=WHITE,
                on_click=lambda e: show_home(),
            )
        )

        page.update()

    def show_subscriptions():
        content.controls.clear()

        subscribed = [
            video
            for video in videos
            if video.get("id") in subscribed_videos
        ]

        content.controls.append(
            ft.Text(
                "Your subscriptions",
                color=WHITE,
                size=25,
                weight=ft.FontWeight.BOLD,
            )
        )

        if not subscribed:
            content.controls.append(
                ft.Text(
                    "You have not subscribed to any videos yet.",
                    color=GRAY,
                )
            )
        else:
            content.controls.append(
                ft.Row(
                    controls=[
                        make_video_card(video)
                        for video in subscribed
                    ],
                    wrap=True,
                    spacing=18,
                    run_spacing=20,
                )
            )

        page.update()

    def show_history():
        content.controls.clear()

        history_videos = [
            video
            for video_id in watch_history
            for video in videos
            if video.get("id") == video_id
        ]

        content.controls.append(
            ft.Text(
                "Watch history",
                color=WHITE,
                size=25,
                weight=ft.FontWeight.BOLD,
            )
        )

        if not history_videos:
            content.controls.append(
                ft.Text(
                    "Your watch history is empty.",
                    color=GRAY,
                )
            )
        else:
            content.controls.append(
                ft.Row(
                    controls=[
                        make_video_card(video)
                        for video in history_videos
                    ],
                    wrap=True,
                    spacing=18,
                    run_spacing=20,
                )
            )

        page.update()

    def sidebar_item(
        label,
        icon,
        on_click,
        selected=False,
    ):
        return ft.Container(
            padding=12,
            border_radius=10,
            bgcolor="#303030" if selected else SIDEBAR,
            ink=True,
            on_click=on_click,
            content=ft.Row(
                spacing=14,
                controls=[
                    ft.Icon(
                        icon,
                        color=RED if selected else WHITE,
                        size=21,
                    ),
                    ft.Text(
                        label,
                        color=WHITE,
                        size=14,
                    ),
                ],
            ),
        )

    sidebar = ft.Container(
        width=195,
        bgcolor=SIDEBAR,
        padding=15,
        content=ft.Column(
            spacing=17,
            controls=[
                ft.Text(
                    "▶️ NotYouTube",
                    size=23,
                    color=RED,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Divider(color="#333333"),
                sidebar_item(
                    "Home",
                    ft.Icons.HOME,
                    on_click=lambda e: show_home(),
                    selected=True,
                ),
                sidebar_item(
                    "Subscriptions",
                    ft.Icons.SUBSCRIPTIONS,
                    on_click=lambda e: show_subscriptions(),
                ),
                sidebar_item(
                    "History",
                    ft.Icons.HISTORY,
                    on_click=lambda e: show_history(),
                ),
                sidebar_item(
                    "Your profile",
                    ft.Icons.PERSON,
                    on_click=lambda e: show_history(),
                ),
                ft.Divider(color="#333333"),
                ft.Text(
                    "YOUR LIBRARY",
                    color=GRAY,
                    size=11,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Text(
                    "More features coming soon...",
                    color="#777777",
                    size=12,
                ),
            ],
        ),
    )

    header = ft.Container(
        padding=15,
        bgcolor=BG,
        content=ft.Row(
            controls=[
                ft.Text(
                    "Explore",
                    size=23,
                    color=WHITE,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Container(width=15),
                search_box,
                ft.Container(
                    padding=10,
                    bgcolor=HOVER,
                    border_radius=30,
                    content=ft.Icon(
                        ft.Icons.PERSON,
                        color=WHITE,
                    ),
                ),
            ],
        ),
    )

    search_box.on_change = lambda e: show_home()

    main_content = ft.Column(
        spacing=0,
        expand=True,
        controls=[
            header,
            ft.Divider(color="#292929"),
            ft.Container(
                padding=20,
                expand=True,
                content=content,
            ),
        ],
    )

    page.add(
        ft.Row(
            spacing=0,
            expand=True,
            vertical_alignment=ft.CrossAxisAlignment.START,
            controls=[
                sidebar,
                ft.Container(
                    content=main_content,
                    expand=True,
                ),
            ],
        )
    )

    # Load videos from the Django REST API.
    try:
        response = httpx.get(
            API_URL,
            timeout=15,
        )
        response.raise_for_status()
        data = response.json()

        if isinstance(data, dict):
            results = data.get("results", [])
        elif isinstance(data, list):
            results = data
        else:
            results = []

        if not isinstance(results, list):
            raise ValueError(
                "The API response does not contain a video list."
            )

        videos.extend(
            video
            for video in results
            if isinstance(video, dict)
        )

        show_home()

    except (httpx.HTTPError, ValueError) as error:
        content.controls.clear()
        content.controls.append(
            ft.Text(
                f"Could not load videos: {error}",
                color=RED,
            )
        )
        page.update()


if __name__ == "__main__":
    ft.run(main)