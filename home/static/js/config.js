// Configuration will be loaded from file
const CONFIG = {
    'prayers': [],
    'general_settings': {},
    'ads_settings': {}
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
                'show_ampm_label': gs.showAmpmLabel === "True",
                'method': gs.method || '',
                'school': gs.school || '0',
                'latitudeAdjustmentMethod': gs.latitudeAdjustmentMethod || '0',
                'tune': gs.tune || '',
            };
            const postPrayerSettings = document.getElementById('post-prayer-settings');
            if (postPrayerSettings) {
                const pps = postPrayerSettings.dataset;
                CONFIG['post_prayer'] = {
                    blankForPrayers: pps.blankForPrayers === "True",
                    athkarForPrayers: pps.athkarForPrayers === "True",
                    blankTimePrayers: (parseInt(pps.blankTimePrayers, 10) || 0) * 60,
                    blankForJumaa: pps.blankForJumaa === "True",
                    athkarForJumaa: pps.athkarForJumaa === "True",
                    blankTimeJumaa: (parseInt(pps.blankTimeJumaa, 10) || 0) * 60,
                    athkarItems: JSON.parse(pps.athkarItems || '[]')
                };
            }
            const jumaaData = document.getElementById('jumaa-times-data');
            if (jumaaData) {
                CONFIG['jumaa_times'] = JSON.parse(jumaaData.dataset.jumaaTimes || '[]');
            }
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
