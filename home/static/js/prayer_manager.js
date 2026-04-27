// Prayer Manager
const PrayerManager = {
    async fetchPrayerTimes() {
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
