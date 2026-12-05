// Configuration is loaded from /api/config/ before the app starts.
const CONFIG = {
    'prayers': [],
    'general_settings': {},
    'ads_settings': {},
};

const ConfigManager = {
    async loadConfig() {
        const response = await fetch('/api/config/', {cache: 'no-store'});
        if (!response.ok) throw new Error(`Config request failed: ${response.status}`);
        const api = await response.json();

        CONFIG['prayers'] = api.prayers
            .filter(p => p.show)
            .map(p => ({
                name: p.name,
                playAthan: p.play_athan,
                playIqama: p.play_iqama,
                nextPrayer: p.next_prayer,
                iqamaTime: p.iqama === null ? '' : String(p.iqama),
            }));

        const g = api.general;
        CONFIG['general_settings'] = {
            'country': g.country,
            'city': g.city,
            'iqama_popup': g.iqama_popup,
            'athan_popup': g.athan_popup,
            'show_ampm': g.show_ampm,
            'show_ampm_label': g.show_ampm_label,
            'method': g.method === null ? '' : String(g.method),
            'school': String(g.school),
            'latitudeAdjustmentMethod': String(g.latitude_adjustment_method),
            'tune': g.tune || '',
        };

        const pp = api.post_prayer;
        CONFIG['post_prayer'] = {
            blankForPrayers: pp.blank_for_prayers,
            athkarForPrayers: pp.athkar_for_prayers,
            blankTimePrayers: pp.blank_time_prayers || 0,
            blankForJumaa: pp.blank_for_jumaa,
            athkarForJumaa: pp.athkar_for_jumaa,
            blankTimeJumaa: pp.blank_time_jumaa || 0,
            athkarItems: pp.athkar_items,
        };
        CONFIG['jumaa_times'] = api.jumaa_times;
        CONFIG['ads_settings'] = {
            'ticker_speed': api.ads.ticker_speed,
            'slideshow_speed': api.ads.slideshow_speed,
        };
    },
};
