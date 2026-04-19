from django.core.management.base import BaseCommand
from django.utils import timezone

from home.models import CustomImage


class Command(BaseCommand):
    help = 'Removes expired images from the database and file system'

    def handle(self, *args, **kwargs):
        expired_images = [img for img in CustomImage.objects.all() if img.is_expired]
        count = len(expired_images)

        for image in expired_images:
            self.stdout.write(f"Deleting expired image: {image.title} (expired after {image.expiry_days} days)")
            # Delete the file from storage
            if image.file:
                image.file.delete(save=False)
            # Delete all renditions
            for rendition in image.renditions.all():
                if rendition.file:
                    rendition.file.delete(save=False)
                rendition.delete()
            # Delete the model instance
            image.delete()

        if count:
            self.stdout.write(self.style.SUCCESS(f"Deleted {count} expired image(s)"))
        else:
            self.stdout.write("No expired images found")
