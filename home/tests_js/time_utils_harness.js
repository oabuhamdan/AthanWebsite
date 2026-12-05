// Runs home/static/js/time_utils.js in a stubbed browser and prints the results as JSON.
// Used by home/tests.py (JsTimeLogicTests).
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const source = fs.readFileSync(path.join(__dirname, '..', 'static', 'js', 'time_utils.js'), 'utf8');

function run(nowIso, general) {
    const NOW = new Date(nowIso).getTime();
    class FakeDate extends Date {
        constructor(...args) { if (args.length === 0) super(NOW); else super(...args); }
        static now() { return NOW; }
    }
    const els = {};
    const get = id => (els[id] = els[id] || {textContent: '', innerHTML: '', style: {}});
    const featuredTimers = [{textContent: ''}];
    const featuredLabels = [{textContent: ''}];
    const document = {
        getElementById: get,
        querySelector: () => null,
        querySelectorAll: sel => sel === '.to-next-athan-featured' ? featuredTimers
            : sel === '.countdown-label-featured' ? featuredLabels : [],
    };
    const CONFIG = {
        general_settings: general,
        post_prayer: {athkarItems: []},
        jumaa_times: [],
        prayers: [
            {name: 'Fajr', nextPrayer: true, athanTime: '05:00', iqamaTime: '05:20'},
            {name: 'Dhuhr', nextPrayer: true, athanTime: '13:00', iqamaTime: '13:30'},
        ],
    };
    const ctx = vm.createContext({CONFIG, document, Date: FakeDate, window: {getComputedStyle: () => ({})}});
    vm.runInContext(source, ctx);
    vm.runInContext('TimeUtils.timeToNextAthan(); TimeUtils.updateCurrentTime();', ctx);
    return {
        label: get('countdown-label').textContent,
        featuredLabel: featuredLabels[0].textContent,
        countdown: get('to-next-athan').textContent,
        featuredCountdown: featuredTimers[0].textContent,
        clock: get('current-time').innerHTML,
        athan12: vm.runInContext('TimeUtils.convertTo12HourFormat("13:05", true)', ctx),
        athan24: vm.runInContext('TimeUtils.convertTo12HourFormat("13:05", false)', ctx),
    };
}

const g12 = {show_ampm: true, show_ampm_label: true};
const out = {
    beforeAthan: run('2026-03-10T04:00:09', g12),          // before Fajr athan -> Next Athan
    betweenAthanIqama: run('2026-03-10T05:10:00', g12),    // after athan, before iqama -> Next Iqama
    afterIqama: run('2026-03-10T05:40:00', g12),           // after iqama -> Next Athan (Dhuhr)
    afternoon12: run('2026-03-10T13:05:09', g12),
    afternoon12NoLabel: run('2026-03-10T13:05:09', {show_ampm: true, show_ampm_label: false}),
    afternoon24: run('2026-03-10T13:05:09', {show_ampm: false, show_ampm_label: true}),
};
console.log(JSON.stringify(out));
