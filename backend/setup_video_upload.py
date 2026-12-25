from pathlib import Path
import shutil
BASE_DIR = Path(__file__).resolve().parent
#Files to update
models_file = BASE_DIR / "videos" / "models.py"
settings_file = BASE_DIR / "config" / "settings.py"
urls_file = BASE_DIR / "config" / "urls.py"
files = [models_file, settings_file, urls_file]
#Check files
for file in files:
 if not file.exists():
     raise FileNotFoundError(f"File not found: {file}")
#Create backups
backup_dir = BASE_DIR / "backup_before_video_upload"
backup_dir.mkdir(exist_ok=True)
for file in files:
     shutil.copy2(
        file,
        backup_dir / file.name
     )

print("Backups created.")
#Update Video model
models = models_file.read_text(encoding="utf-8")
if "video_file =" not in models:
    old_line = "video_url = models.URLField(blank=True)"

if old_line not in models:
    raise RuntimeError(
        "Could not find video_url field. "
        "No model changes were made."
    )

models = models.replace(
    old_line,
    old_line + "\n    video_file = models.FileField("
    "upload_to='videos/', blank=True, null=True)"
    )

models_file.write_text(models, encoding="utf-8")


#Configure media settings
settings = settings_file.read_text(encoding="utf-8")
if "MEDIA_URL" not in settings:
    settings += """

# Uploaded media files
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
"""
settings_file.write_text(settings, encoding="utf-8")
#Configure media URLs for development
urls = urls_file.read_text(encoding="utf-8")

if "static(settings.MEDIA_URL" not in urls:
     urls += """
#Serve uploaded files during development
from django.conf import settings
from django.conf.urls.static import static


if settings.DEBUG:
     urlpatterns += static(
         settings.MEDIA_URL,
         document_root=settings.MEDIA_ROOT
 )
 """
urls_file.write_text(urls, encoding="utf-8")
print("Video upload configuration completed!")
print("Existing video URL support is preserved.")
print("Backup folder: backup_before_video_upload")