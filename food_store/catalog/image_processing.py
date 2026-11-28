from io import BytesIO
from pathlib import Path
from typing import TYPE_CHECKING

from django.core.files.base import ContentFile
from PIL import Image, ImageOps

if TYPE_CHECKING:
    from .models import Product


IMAGE_VARIANTS = (
    ('image_small', (150, 150)),
    ('image_medium', (500, 500)),
    ('image_large', (1200, 1200)),
)


def create_product_image_variants(product: 'Product') -> None:
    with product.image.open('rb') as original:
        source = Image.open(original)
        source.load()

    stem = Path(product.image.name).stem
    for field_name, size in IMAGE_VARIANTS:
        resized = ImageOps.fit(
            source,
            size,
            method=Image.Resampling.LANCZOS,
        )
        has_transparency = (
            resized.mode in ('RGBA', 'LA')
            or 'transparency' in resized.info
        )
        if has_transparency:
            rgba_image = resized.convert('RGBA')
            rgb_image = Image.new('RGB', resized.size, 'white')
            rgb_image.paste(rgba_image, mask=rgba_image.getchannel('A'))
            resized = rgb_image
        elif resized.mode != 'RGB':
            resized = resized.convert('RGB')

        buffer = BytesIO()
        resized.save(buffer, format='JPEG', quality=90)
        getattr(product, field_name).save(
            f'{stem}_{field_name.removeprefix("image_")}.jpg',
            ContentFile(buffer.getvalue()),
            save=False,
        )

    product.save(
        update_fields=[field_name for field_name, _ in IMAGE_VARIANTS]
    )
