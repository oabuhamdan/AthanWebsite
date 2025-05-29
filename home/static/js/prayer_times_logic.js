// Configuration will be loaded from file
const CONFIG = {
    'prayers': [],
    'general_settings': {},
    'ads_settings': {}
};
// Time Utilities
const TimeUtils = {
    convertTo12HourFormat(time24, includeAMPM = false) {
        if (!time24 || !time24.includes(':')) return time24;

        const [hours, minutes] = time24.split(':').map(Number);
        const hours12 = hours % 12 || 12;
        const modifier = hours >= 12 ? 'PM' : 'AM';

        return includeAMPM ?
            `${hours12}:${String(minutes).padStart(2, '0')}<span class="ampm">${modifier}</span>` :
            `${hours12}:${String(minutes).padStart(2, '0')}`;
    },

    addMinutesToTime(time24, minutes) {
        if (!time24 || !time24.includes(':')) return time24;

        const [hours, mins] = time24.split(':').map(Number);
        const date = new Date();
        date.setHours(hours, mins + parseInt(minutes), 0);
        return `${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`;
    },

    updateCurrentTime() {
        const now = new Date();
        const hours = now.getHours();
        const minutes = now.getMinutes();
        const seconds = now.getSeconds();
        const modifier = hours >= 12 ? 'PM' : 'AM';
        const hours12 = hours % 12 || 12;
        const timeString = `${String(hours12).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}<span class="ampm">${modifier}</span>`;
        document.getElementById('current-time').innerHTML = timeString;
    },

    timeToNextAthan() {
        const now = new Date();
        const prayerTimes = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]
            .map(prayer => TimeUtils.createTimeDate(PrayerManager.prayerTimes[prayer]));

        // Handle next day's Fajr if current time is after Isha
        if (now > prayerTimes[4]) {
            const nextDayFajr = new Date(prayerTimes[0]);
            nextDayFajr.setDate(nextDayFajr.getDate() + 1);
            prayerTimes.push(nextDayFajr);
        }

        const upcomingPrayer = prayerTimes.find(time => time > now);

        if (upcomingPrayer) {
            const diff = upcomingPrayer - now;
            const hours = Math.floor(diff / (1000 * 60 * 60));
            const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
            const seconds = Math.floor((diff % (1000 * 60)) / 1000);
            document.getElementById("to-next-athan").textContent =
                `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
        }
    },

    createTimeDate(timeStr) {
        const now = new Date();
        if (!timeStr || !timeStr.includes(':')) return now;

        const [hours, minutes] = timeStr.split(':').map(Number);
        return new Date(now.getFullYear(), now.getMonth(), now.getDate(), hours, minutes);
    }
};

// Configuration Manager
const ConfigManager = {
    loadConfig() {
        const prayerCards = document.querySelectorAll("#Fajr, #Sunrise, #Dhuhr, #Asr, #Maghrib, #Isha");
        for (let i = 0; i < prayerCards.length; i++) {
            const data = prayerCards[i].dataset;
            if (data.show === "False") continue;
            CONFIG['prayers'].push({...data});
        }
        const generalSettings = document.getElementById('general-settings');
        if (generalSettings) {
            CONFIG['general_settings'] = {
                'country': generalSettings.dataset.contry || "USA",
                'city': generalSettings.dataset.city || "Arlington",
                'iqama_popup': generalSettings.dataset.showIqamaPopup === "True" || true,
                'athan_popup': generalSettings.dataset.showAthanPopup === "True" || true,
                'show_ampm': generalSettings.dataset.showAmpm === "True" || false,
            };
            const adsSettings = document.getElementById('ads-settings');
            if (adsSettings) {
                CONFIG['ads_settings'] = {
                    'ticker_speed': parseInt(adsSettings.dataset.tickerSpeed, 10) || 30,
                    'slideshow_speed': parseInt(adsSettings.dataset.slideshowSpeed, 10) || 30,
                };
            }
        }
    },
};

// Prayer Manager
const PrayerManager = {
    prayerTimes: {},

    async fetchPrayerTimes() {
// Read the data attributes
        const country = CONFIG['general_settings']['country'];
        const city = CONFIG['general_settings']['city'];
        const url = `https://api.aladhan.com/v1/timingsByCity/today?city=${encodeURIComponent(city)}&country=${encodeURIComponent(country)}`;
        try {
            const response = await fetch(url);
            const data = await response.json();
            const timings = data.data.timings;
            const hijriDate = data.data.date.hijri;

            this.prayerTimes = timings; // Store the original 24-hour times
            this.updateAthanTimes(timings);
            this.updateIqamahTimes(timings);
            this.updateHijriDate(hijriDate);

        } catch (error) {
            console.error("Error fetching prayer times:", error);
        }
    },

    updateHijriDate(hijriDate) {
        const [day, month, year] = hijriDate.date.split("-");
        const formattedDate = `${day} ${hijriDate.month.en} ${year}`;
        document.getElementById("hijri-date").textContent = formattedDate;
    },

    updateAthanTimes(timings) {
        CONFIG["prayers"].forEach((prayer) => {
            const name = prayer.name;
            document.getElementById(`${name}-athan`).innerHTML =
                TimeUtils.convertTo12HourFormat(timings[name], CONFIG['general_settings']['show_ampm']);
        });
    },

    updateIqamahTimes(timings) {
        const isOnlyDigits = str => /^\d+$/.test(str);
        CONFIG["prayers"].forEach((prayer) => {
            const athanTime = timings[prayer.name]
            let iqamaTime = prayer.iqamaTime;

            if (isOnlyDigits(iqamaTime)) {
                iqamaTime = TimeUtils.addMinutesToTime(athanTime, iqamaTime);
            }
            document.getElementById(`${prayer.name}-iqama`).innerHTML =
                TimeUtils.convertTo12HourFormat(iqamaTime, CONFIG['general_settings']['show_ampm']);

            NotificationManager.schedulePrayerNotifications(prayer.name, athanTime, iqamaTime);
        });
    },
};

// Notification Manager
const NotificationManager = {
    schedulePrayerNotifications(prayerName, athanTime, iqamahTime) {
        const now = new Date();
        const athanDate = TimeUtils.createTimeDate(athanTime);
        const iqamahDate = TimeUtils.createTimeDate(iqamahTime);
        const tile = document.getElementById(`${prayerName}`);

        // Clear existing highlight
        tile.classList.remove('current-prayer');

        if (now >= athanDate && now < iqamahDate) {
            this.handleCurrentPrayer(tile, prayerName, iqamahDate);
        } else if (now < athanDate) {
            this.handleUpcomingPrayer(tile, prayerName, athanDate, iqamahDate);
            // Schedule Athan notification at athan time
            const timeUntilAthan = athanDate - now;
            if (CONFIG['general_settings']['athan_popup'] && timeUntilAthan > 0) {
                setTimeout(() => {
                    this.showAthanNotification(prayerName);
                }, timeUntilAthan);
            }
        }
    },

    handleCurrentPrayer(tile, prayerName, iqamahDate) {
        const now = new Date();
        tile.classList.add('current-prayer');

        const timeUntilIqamah = iqamahDate - now;

        if (timeUntilIqamah > 0) {
            setTimeout(() => {
                tile.classList.remove('current-prayer');
            }, timeUntilIqamah);

            const timeUntilNotification = timeUntilIqamah - (30 * 1000);
            if (CONFIG['general_settings']['iqama_popup'] && timeUntilNotification > 0) {
                setTimeout(() => {
                    this.showIqamahNotification(prayerName);
                }, timeUntilNotification);
            }
        }
    },

    handleUpcomingPrayer(tile, prayerName, athanDate, iqamahDate) {
        const now = new Date();
        const timeUntilAthan = athanDate - now;
        const timeUntilIqamah = iqamahDate - now;

        if (timeUntilAthan > 0) {
            setTimeout(() => {
                tile.classList.add('current-prayer');
            }, timeUntilAthan);
        }

        if (timeUntilIqamah > 0) {
            setTimeout(() => {
                tile.classList.remove('current-prayer');
            }, timeUntilIqamah);

            const timeUntilNotification = timeUntilIqamah - (30 * 1000);
            if (timeUntilNotification > 0) {
                setTimeout(() => {
                    this.showIqamahNotification(prayerName);
                }, timeUntilNotification);
            }
        }
    },

    showIqamahNotification(prayerName) {
        this.showPopup(`${iqamaNotifCounter} Seconds to ${prayerName} Iqama!`, 30);
        this.playSound('iqama');
    },

    showAthanNotification(prayerName) {
        this.showPopup(`${prayerName} Athan Right Now!`, 30);
        this.playSound('athan');
    },


    showPopup(message, notifCounter) {
        const popup = document.getElementById("notification-popup");
        const popupMessage = document.getElementById("popup-message");
        popupMessage.textContent = message;
        popup.classList.add("active");

        setTimeout(() => {
            popup.classList.remove("active");
        }, notifCounter * 1000);
    },

    playSound(type) {
        const audio = document.getElementById(`${type}-audio`);
        if (audio) {
            audio.play().catch((e) => {
                console.error("Audio playback failed:", e);
            });
        } else {
            console.warn(`Audio element #${type}-audio not found!`);
        }
    }
};

// Scheduler Management
const ScheduleManager = {
    schedulePrayerTimesFetch() {
        const scheduleNextFetch = () => {
            const now = new Date();
            const nextFetch = new Date(now);
            nextFetch.setHours(3, 0, 0, 0);

            if (now > nextFetch) nextFetch.setDate(nextFetch.getDate() + 1);

            setTimeout(() => {
                PrayerManager.fetchPrayerTimes();
                scheduleNextFetch();
            }, nextFetch - now);
        };

        scheduleNextFetch();
    }
};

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

// Initialization
async function initialize() {
    ConfigManager.loadConfig();
    await PrayerManager.fetchPrayerTimes();
    TimeUtils.updateCurrentTime();
    ScheduleManager.schedulePrayerTimesFetch();
    UIManager.initializeSlideshow();
    UIManager.initializeNewsTicker();
    setInterval(TimeUtils.updateCurrentTime, 1000);
    if (document.getElementById("to-next-athan") !== null) {
        setInterval(TimeUtils.timeToNextAthan, 1000);
    }
    setTimeout(() => {
        location.reload();
    }, 21600000); //43200000 (12 hours in milliseconds) - currently set to 6 hours
}

initialize();