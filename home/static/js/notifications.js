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
