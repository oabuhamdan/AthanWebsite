// Standalone prayer-times widget for the home page. Does not depend on the
// prayer-screen globals (CONFIG, TimeUtils, ...).
(function () {
    'use strict';

    var PRAYERS = ['Fajr', 'Dhuhr', 'Asr', 'Maghrib', 'Isha'];
    var cache = null;

    function pad(n) { return String(n).padStart(2, '0'); }

    function cleanTime(t) { return String(t || '').split(' ')[0]; }

    function addMinutes(time24, minutes) {
        var p = time24.split(':').map(Number);
        var total = (p[0] * 60 + p[1] + parseInt(minutes, 10)) % 1440;
        return pad(Math.floor(total / 60)) + ':' + pad(total % 60);
    }

    function format(time24, use12, showLabel) {
        if (!time24 || time24.indexOf(':') < 0) return '--:--';
        var p = time24.split(':').map(Number);
        if (!use12) return pad(p[0]) + ':' + pad(p[1]);
        var h = p[0] % 12 || 12;
        var out = h + ':' + pad(p[1]);
        return showLabel ? out + ' ' + (p[0] >= 12 ? 'PM' : 'AM') : out;
    }

    function load() {
        if (cache) return cache;
        cache = fetch('/api/config/', {cache: 'no-store'}).then(function (r) {
            if (!r.ok) throw new Error('config ' + r.status);
            return r.json();
        }).then(function (api) {
            var g = api.general;
            var url = 'https://api.aladhan.com/v1/timingsByCity/today?city=' + encodeURIComponent(g.city) +
                '&country=' + encodeURIComponent(g.country);
            if (g.method !== null && g.method !== undefined && g.method !== '') url += '&method=' + g.method;
            if (g.school && String(g.school) !== '0') url += '&school=' + g.school;
            if (g.latitude_adjustment_method && String(g.latitude_adjustment_method) !== '0') {
                url += '&latitudeAdjustmentMethod=' + g.latitude_adjustment_method;
            }
            if (g.tune) url += '&tune=' + encodeURIComponent(g.tune);
            return fetch(url).then(function (r) {
                if (!r.ok) throw new Error('aladhan ' + r.status);
                return r.json();
            }).then(function (data) {
                return {api: api, timings: data.data.timings};
            });
        });
        return cache;
    }

    function render(widget, result) {
        var g = result.api.general;
        var use12 = !!g.show_ampm;
        var showLabel = g.show_ampm_label !== false;
        var iqamaByName = {};
        (result.api.prayers || []).forEach(function (p) { iqamaByName[p.name] = p.iqama; });

        PRAYERS.forEach(function (name) {
            var card = widget.querySelector('[data-prayer="' + name + '"]');
            if (!card) return;
            var athan = cleanTime(result.timings[name]);
            var iqama = iqamaByName[name];
            var iqamaText = '--:--';
            if (athan && iqama !== null && iqama !== undefined && String(iqama) !== '') {
                var s = String(iqama);
                iqamaText = format(/^\d+$/.test(s) ? addMinutes(athan, s) : s, use12, showLabel);
            }
            card.querySelector('.w-athan').textContent = format(athan, use12, showLabel);
            card.querySelector('.w-iqama').textContent = iqamaText;
        });
        widget.classList.add('is-loaded');
    }

    function init(widget) {
        load().then(function (result) { render(widget, result); }).catch(function (err) {
            console.error('Prayer widget failed', err);
            widget.classList.add('is-error');
            var msg = widget.querySelector('.prayer-widget-error');
            if (msg) msg.hidden = false;
        });
    }

    function boot() {
        document.querySelectorAll('.prayer-widget').forEach(init);
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
    else boot();
})();
