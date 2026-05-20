from pydantic import BaseModel

class Frame(BaseModel):
    image: str
    stream_id: str = "default"
    subtitle_text: str | None = None
    subtitle_crop: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    page_title: str | None = None
    site_url: str | None = None