// Time Utilities
const TimeUtils = {
    convertTo12HourFormat(time24, includeAMPM = false) {
        if (!time24 || !time24.includes(':')) return time24;

        const [hours, minutes] = time24.split(':').map(Number);
        const hours12 = hours % 12 || 12;
        const modifier = hours >= 12 ? 'PM' : 'AM';

        const showLabel = CONFIG['general_settings'] && CONFIG['general_settings']['show_ampm_label'] !== false;

        return includeAMPM ?
            `${hours12}:${String(minutes).padStart(2, '0')}${showLabel ? `<span class="ampm">${modifier}</span>` : ''}` :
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
        const showLabel = CONFIG['general_settings'] && CONFIG['general_settings']['show_ampm_label'] !== false;
        const ampmStr = (is12Hr && showLabel) ? `<span class="ampm">${modifier}</span>` : '';
        const timeString = `${String(displayHours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}${ampmStr}`;
        document.getElementById('current-time').innerHTML = timeString;
    },

    timeToNextAthan() {
        const now = new Date();
        const pps = CONFIG['post_prayer'] || {};
        
        let targetTime = null;
        let currentState = 'normal'; // 'normal', 'to_iqama', 'blank', 'athkar'
        let currentAthkarIndex = -1;

        const events = [];
        const isFriday = now.getDay() === 5;
        
        CONFIG['prayers'].forEach(prayer => {
            if (prayer.nextPrayer !== "True") return;
            const athanTime = TimeUtils.createTimeDate(prayer.athanTime);
            const iqamaTime = TimeUtils.createTimeDate(prayer.iqamaTime);
            
            const isSunrise = prayer.name.toLowerCase() === 'sunrise';
            const blankDuration = (pps.blankTimePrayers || 0) * 1000;
            const blankEndTime = new Date(iqamaTime.getTime() + blankDuration);
            let totalAthkarDuration = 0;
            if (pps.athkarItems) {
                pps.athkarItems.forEach(item => totalAthkarDuration += item.duration * 1000);
            }
            const athkarEndTime = new Date(blankEndTime.getTime() + totalAthkarDuration);

            if (now >= athanTime && now < iqamaTime) {
                currentState = 'to_iqama';
                targetTime = iqamaTime;
            } else if (!isSunrise && pps.blankForPrayers && now >= iqamaTime && now < blankEndTime) {
                currentState = 'blank';
            } else if (!isSunrise && pps.athkarForPrayers && now >= blankEndTime && now < athkarEndTime) {
                currentState = 'athkar';
                let elapsed = now - blankEndTime;
                let cumulative = 0;
                for (let i = 0; i < pps.athkarItems.length; i++) {
                    cumulative += pps.athkarItems[i].duration * 1000;
                    if (elapsed < cumulative) {
                        currentAthkarIndex = i;
                        break;
                    }
                }
            }
            
            events.push({ time: athanTime });
            const tomorrowAthan = new Date(athanTime);
            tomorrowAthan.setDate(tomorrowAthan.getDate() + 1);
            events.push({ time: tomorrowAthan });
        });

        if (isFriday && CONFIG['jumaa_times']) {
            CONFIG['jumaa_times'].forEach(jumaa => {
                const jumaaTime = TimeUtils.createTimeDate(jumaa.time);
                const blankDuration = (pps.blankTimeJumaa || 0) * 1000;
                const blankEndTime = new Date(jumaaTime.getTime() + blankDuration);
                let totalAthkarDuration = 0;
                if (pps.athkarItems) {
                    pps.athkarItems.forEach(item => totalAthkarDuration += item.duration * 1000);
                }
                const athkarEndTime = new Date(blankEndTime.getTime() + totalAthkarDuration);

                if (pps.blankForJumaa && now >= jumaaTime && now < blankEndTime) {
                    currentState = 'blank';
                } else if (pps.athkarForJumaa && now >= blankEndTime && now < athkarEndTime) {
                    currentState = 'athkar';
                    let elapsed = now - blankEndTime;
                    let cumulative = 0;
                    for (let i = 0; i < pps.athkarItems.length; i++) {
                        cumulative += pps.athkarItems[i].duration * 1000;
                        if (elapsed < cumulative) {
                            currentAthkarIndex = i;
                            break;
                        }
                    }
                }
            });
        }

        const overlay = document.getElementById('post-prayer-overlay');
        const athkarContainer = document.getElementById('athkar-container');
        const athkarArabic = document.getElementById('athkar-arabic');
        const athkarEnglish = document.getElementById('athkar-english');
        
        // Ensure overlay is inside .container if it exists
        const container = document.querySelector('.container');
        if (container && overlay && overlay.parentElement !== container) {
            container.style.position = 'relative';
            container.appendChild(overlay);
            overlay.style.position = 'absolute';
            overlay.style.width = '100%';
            overlay.style.height = '100%';
            overlay.style.top = '0';
            overlay.style.left = '0';
            overlay.style.borderRadius = window.getComputedStyle(container).borderRadius || '0';
        }

        if (currentState === 'blank') {
            if (overlay) {
                overlay.style.display = 'flex';
                overlay.style.backgroundColor = 'rgba(0, 0, 0, 0.95)';
                athkarContainer.style.display = 'none';
            }
        } else if (currentState === 'athkar') {
            if (overlay) {
                overlay.style.display = 'flex';
                // Similar color to primary color, using CSS var if available
                overlay.style.background = 'linear-gradient(135deg, var(--primary-color, rgba(0,0,0,0.9)), var(--secondary-color, rgba(0,0,0,0.8)))';
                athkarContainer.style.display = 'flex';
                athkarContainer.style.background = 'transparent'; // Remove inner background
                athkarContainer.style.animation = 'none'; // Ensure no beating
                athkarContainer.style.width = '100%';
                athkarContainer.style.height = '100%';
                athkarContainer.style.boxSizing = 'border-box';
                if (currentAthkarIndex >= 0 && pps.athkarItems && pps.athkarItems[currentAthkarIndex]) {
                    const item = pps.athkarItems[currentAthkarIndex];
                    athkarArabic.textContent = item.arabic;
                    athkarEnglish.textContent = item.english;
                }
            }
        } else {
            if (overlay) overlay.style.display = 'none';
            
            if (currentState === 'normal') {
                const futureEvents = events.filter(e => e.time > now).sort((a, b) => a.time - b.time);
                if (futureEvents.length > 0) {
                    targetTime = futureEvents[0].time;
                }
            }

            if (targetTime) {
                const diff = targetTime - now;
                const hours = Math.floor(diff / (1000 * 60 * 60));
                const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
                const seconds = Math.floor((diff % (1000 * 60)) / 1000);
                const timeStr = `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
                
                const mainTimer = document.getElementById("to-next-athan");
                if (mainTimer) mainTimer.textContent = timeStr;
                const featuredTimers = document.querySelectorAll(".to-next-athan-featured");
                featuredTimers.forEach(timer => timer.textContent = timeStr);
                
                const labelElem = document.getElementById('countdown-label');
                if (labelElem) labelElem.textContent = currentState === 'to_iqama' ? 'Next Iqama' : 'Next Athan';
                const featuredLabelElems = document.querySelectorAll('.countdown-label-featured');
                featuredLabelElems.forEach(elem => elem.textContent = currentState === 'to_iqama' ? 'Iqama in:' : 'Athan in:');
            }
        }
    },

    createTimeDate(timeStr) {
        const now = new Date();
        if (!timeStr || !timeStr.includes(':')) return now;

        const [hours, minutes] = timeStr.split(':').map(Number);
        return new Date(now.getFullYear(), now.getMonth(), now.getDate(), hours, minutes);
    }
};
