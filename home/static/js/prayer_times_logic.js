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
            `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}`;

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
        const is12Hr = CONFIG['general_settings']['show_ampm'];
        const displayHours = is12Hr ? hours12 : hours;
        const ampmStr = is12Hr ? `<span class="ampm">${modifier}</span>` : '';
        const timeString = `${String(displayHours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}${ampmStr}`;
        document.getElementById('current-time').innerHTML = timeString;
    },

    timeToNextAthan() {
        const now = new Date();
        const useIqama = CONFIG['general_settings']['countdown_display'] === 'iqama';
        const labelElem = document.getElementById('countdown-label');
        if (labelElem) {
            labelElem.textContent = useIqama ? 'Next Iqama' : 'Next Athan';
        }
        const featuredLabelElems = document.querySelectorAll('.countdown-label-featured');
        featuredLabelElems.forEach(elem => {
            elem.textContent = useIqama ? 'Iqama in:' : 'Athan in:';
        });
        const prayerTimes = CONFIG['prayers'].filter(prayer => prayer.nextPrayer === "True")
            .map(prayer => TimeUtils.createTimeDate(useIqama ? prayer.iqamaTime : prayer.athanTime));

        // Handle next day's Fajr if current time is after Isha
        if (now > prayerTimes[prayerTimes.length - 1]) {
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
            const timeStr = `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
            const mainTimer = document.getElementById("to-next-athan");
            if (mainTimer) mainTimer.textContent = timeStr;
            const featuredTimers = document.querySelectorAll(".to-next-athan-featured");
            featuredTimers.forEach(timer => timer.textContent = timeStr);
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
            const gs = generalSettings.dataset;
            CONFIG['general_settings'] = {
                'country': gs.country,
                'city': gs.city,
                'iqama_popup': gs.showIqamahPopup === "True",
                'athan_popup': gs.showAthanPopup === "True",
                'show_ampm': gs.showAmpm === "True",
                'countdown_display': gs.countdownDisplay || 'athan',
                'method': gs.method || '',
                'school': gs.school || '0',
                'latitudeAdjustmentMethod': gs.latitudeAdjustmentMethod || '0',
                'tune': gs.tune || '',
            };
            const adsSettings = document.getElementById('ads-settings');
            if (adsSettings) {
                CONFIG['ads_settings'] = {
                    'ticker_speed': parseInt(adsSettings.dataset.tickerSpeed, 10),
                    'slideshow_speed': parseInt(adsSettings.dataset.slideshowSpeed, 10),
                };
            }
        }
    },
};

// Prayer Manager
const PrayerManager = {
    async fetchPrayerTimes() {
// Read the data attributes
        const gs = CONFIG['general_settings'];
        const country = gs['country'];
        const city = gs['city'];
        let url = `https://api.aladhan.com/v1/timingsByCity/today?city=${encodeURIComponent(city)}&country=${encodeURIComponent(country)}`;

        // Append advanced API parameters if configured
        if (gs['method']) url += `&method=${gs['method']}`;
        if (gs['school'] && gs['school'] !== '0') url += `&school=${gs['school']}`;
        if (gs['latitudeAdjustmentMethod'] && gs['latitudeAdjustmentMethod'] !== '0') url += `&latitudeAdjustmentMethod=${gs['latitudeAdjustmentMethod']}`;
        if (gs['tune']) url += `&tune=${encodeURIComponent(gs['tune'])}`;

        try {
            const response = await fetch(url);
            const data = await response.json();
            const timings = data.data.timings;
            const hijriDate = data.data.date.hijri;

            this.updateAthanTimes(timings);
            this.updateIqamahTimes(timings);
            this.updateHijriDate(hijriDate);

            // Dispatch event so style-specific JS can react (e.g. styles 3-4 card layout)
            document.dispatchEvent(new CustomEvent('prayerTimesReady', {
                detail: { prayerTimes: timings }
            }));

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
            prayer.athanTime = timings[name];
            document.getElementById(`${name}-athan`).innerHTML =
                TimeUtils.convertTo12HourFormat(timings[name], CONFIG['general_settings']['show_ampm']);
        });
    },

    updateIqamahTimes(timings) {
        const isOnlyDigits = str => /^\d+$/.test(str);
        CONFIG["prayers"].forEach((prayer) => {
            let iqamaTime = prayer.iqamaTime;
            if (isOnlyDigits(iqamaTime)) {
                iqamaTime = TimeUtils.addMinutesToTime(timings[prayer.name], iqamaTime);
            }
            prayer.iqamaTime = iqamaTime;
            document.getElementById(`${prayer.name}-iqama`).innerHTML =
                TimeUtils.convertTo12HourFormat(iqamaTime, CONFIG['general_settings']['show_ampm']);
        });
    },
};

// Notification Manager
const NotificationManager = {
    schedulePrayersNotifications() {
        const now = new Date();
        if (now.getDay() === 5) { // Filter out Dhuhr if it's Jumaa; Athan and Iqama are manual
            CONFIG['prayers'] = CONFIG['prayers'].filter(prayer => prayer.name !== "Dhuhr");
        }
        for (const prayer of CONFIG['prayers']) {
            const athanDate = TimeUtils.createTimeDate(prayer.athanTime);
            const iqamahDate = TimeUtils.createTimeDate(prayer.iqamaTime);
            const tile = document.getElementById(prayer.name);
            const timeUntilAthan = athanDate - now;
            const timeUntilIqamah = iqamahDate - now;

            if (timeUntilAthan > 0) {
                setTimeout(() => {
                    tile.classList.add('current-prayer');
                    if (prayer.playAthan === "True") {
                        this.showAthanNotification(prayer.name);
                    }
                }, timeUntilAthan);
            }

            if (timeUntilIqamah > 0) {
                setTimeout(() => {
                    tile.classList.remove('current-prayer');
                }, timeUntilIqamah);

                const timeUntilNotification = timeUntilIqamah - (30 * 1000);

                if (prayer.playIqama === "True" && timeUntilNotification > 0) {
                    setTimeout(() => {
                        this.showIqamahNotification(prayer.name);
                    }, timeUntilNotification);
                }
            }

        }
    },

    showIqamahNotification(prayerName) {
        this.showPopup(`30 Seconds to ${prayerName} Iqama!`, 30);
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
    scheduleReloadAt3AM() {
        const now = new Date();
        const nextReload = new Date();

        nextReload.setHours(3, 0, 0, 0); // Set to 3:00:00 AM today
        if (now >= nextReload) {
            // If it's already past 3 AM today, schedule for tomorrow
            nextReload.setDate(nextReload.getDate() + 1);
        }
        const timeUntilReload = nextReload - now;
        console.log(`Page will reload in ${timeUntilReload / 1000 / 60} minutes.`);
        setTimeout(() => {
            location.reload(); // Reloads the page
        }, timeUntilReload);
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
    NotificationManager.schedulePrayersNotifications();
    TimeUtils.updateCurrentTime();
    UIManager.initializeSlideshow();
    UIManager.initializeNewsTicker();
    setInterval(TimeUtils.updateCurrentTime, 1000);
    if (document.getElementById("to-next-athan") !== null || document.querySelector(".to-next-athan-featured") !== null) {
        setInterval(TimeUtils.timeToNextAthan, 1000);
    }
    ScheduleManager.scheduleReloadAt3AM()
}

initialize();