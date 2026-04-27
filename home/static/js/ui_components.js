const UIManager = {
    initializeNewsTicker() {
        const ticker = document.getElementById("news-ticker");
        if (ticker) {
            const tickerContent = document.querySelector(".ticker-content");

            ticker.style.display = 'block';

            // Get the width of the content (how far it needs to scroll)
            const contentWidth = tickerContent.offsetWidth;

            // CONFIG['ads_settings']['ticker_speed'] should be px per second, or whatever you use
            const duration = contentWidth / CONFIG['ads_settings']['ticker_speed'];

            // Set the animation with the correct duration
            tickerContent.style.animation = `ticker-scroll ${duration}s linear infinite`;
        }
    },

    initializeSlideshow() {
        const slide_show = document.getElementById("slide-show");
        if (slide_show) {
            const images = slide_show.querySelectorAll(".slideshow-image");
            let currentImageIndex = 0;

            function changeSlideshowImage() {
                if (images.length === 0) return;

                images[currentImageIndex].classList.remove("active");
                currentImageIndex = (currentImageIndex + 1) % images.length;
                images[currentImageIndex].classList.add("active");
            }

            if (images.length > 0) {
                images[0].classList.add("active");
            }
            setInterval(changeSlideshowImage, CONFIG['ads_settings']['slideshow_speed'] * 1000);
        }
    }
};
