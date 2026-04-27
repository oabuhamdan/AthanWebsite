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
