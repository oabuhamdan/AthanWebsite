from django.core.management.base import BaseCommand
from django.utils import timezone

from home.models import CustomImage


class Command(BaseCommand):
    help = 'Removes expired images from the database and file system'

    def handle(self, *args, **kwargs):
        today = timezone.now().date()
        expired_images = CustomImage.objects.filter(expiry_date__lte=today)
        count = expired_images.count()

        for image in expired_images:
            self.stdout.write(f"Deleting expired image: {image.title} (expired {image.expiry_date})")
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
