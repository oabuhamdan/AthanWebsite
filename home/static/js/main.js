// Initialization
async function initialize() {
    await ConfigManager.loadConfig();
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
