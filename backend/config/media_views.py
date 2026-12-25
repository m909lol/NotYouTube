
import mimetypes
from pathlib import Path

from django.conf import settings
from django.http import HttpResponse, StreamingHttpResponse
from django.views.decorators.http import require_GET


@require_GET
def serve_video(request, filename):
    media_root = Path(settings.MEDIA_ROOT).resolve()
    video_dir = (media_root / "videos").resolve()
    file_path = (video_dir / filename).resolve()

    # Prevent access to files outside the videos directory
    try:
        file_path.relative_to(video_dir)
    except ValueError:
        return HttpResponse(status=404)

    if not file_path.is_file():
        return HttpResponse(status=404)

    file_size = file_path.stat().st_size
    content_type = mimetypes.guess_type(file_path.name)[0]
    content_type = content_type or "application/octet-stream"

    range_header = request.headers.get("Range")
    start = 0
    end = file_size - 1
    status = 200

    if range_header:
        try:
            unit, value = range_header.split("=", 1)

            if unit != "bytes" or "," in value:
                raise ValueError

            first, last = value.split("-", 1)

            if first:
                start = int(first)
                end = int(last) if last else file_size - 1
            else:
                length = int(last)
                start = max(file_size - length, 0)

            if start < 0 or start >= file_size or end < start:
                raise ValueError

            end = min(end, file_size - 1)
            status = 206

        except (ValueError, TypeError):
            response = HttpResponse(status=416)
            response["Content-Range"] = f"bytes */{file_size}"
            return response

    length = end - start + 1

    def file_iterator():
        with open(file_path, "rb") as video:
            video.seek(start)
            remaining = length

            while remaining > 0:
                chunk = video.read(min(8192, remaining))

                if not chunk:
                    break

                remaining -= len(chunk)
                yield chunk

    response = StreamingHttpResponse(
        file_iterator(),
        status=status,
        content_type=content_type,
    )

    response["Accept-Ranges"] = "bytes"
    response["Content-Length"] = str(length)

    if status == 206:
        response["Content-Range"] = (
            f"bytes {start}-{end}/{file_size}"
        )

    return response
