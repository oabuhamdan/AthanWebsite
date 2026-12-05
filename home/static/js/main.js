// Initialization
async function loadConfigWithRetry() {
    // A kiosk may reload while the server restarts; keep trying instead of showing a blank screen.
    for (;;) {
        try {
            await ConfigManager.loadConfig();
            return;
        } catch (error) {
            console.error("Could not load configuration, retrying in 10s:", error);
            await new Promise(resolve => setTimeout(resolve, 10000));
        }
    }
}

async function initialize() {
    await loadConfigWithRetry();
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
