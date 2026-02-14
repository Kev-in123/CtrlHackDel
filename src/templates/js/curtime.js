/**
 * curtime.js - Dynamic Recap Trigger
 */

let lectureData = null;
let lastTriggeredRecap = null;

async function startMonitoring() {
    const iframe = document.getElementById('youtubePlayer');
    if (!iframe) return;

    // 1. Fetch the JSON data
    try {
        const response = await fetch('data.json');
        lectureData = await response.json();
        console.log("curtime.js: JSON Loaded", lectureData);
    } catch (e) {
        console.error("curtime.js: Failed to load JSON", e);
        return;
    }

    // 2. Initial Handshake with YouTube
    iframe.contentWindow.postMessage(JSON.stringify({
        "event": "listening",
        "id": 1,
        "channel": "widget"
    }), "*");

    // 3. Start the time-check loop
    setInterval(() => {
        iframe.contentWindow.postMessage(JSON.stringify({
            "event": "command",
            "func": "getCurrentTime"
        }), "*");
    }, 500);
}

window.addEventListener('message', function(event) {
    if (!event.origin.includes("youtube.com")) return;

    try {
        const data = JSON.parse(event.data);
        if (data.event === 'infoDelivery' && data.info && data.info.currentTime) {
            const time = data.info.currentTime;
            checkRecapPoints(time);
        }
    } catch (e) {}
});

function checkRecapPoints(currentTime) {
    if (!lectureData || !lectureData.segments) return;

    lectureData.segments.forEach((seg, index) => {
        if (seg.type === 'RECAP') {
            const endTime = seg.start + seg.duration;

            // Trigger when the video reaches the end of the recap segment
            // We use a small window (0.8s) to ensure we catch it
            if (currentTime >= (endTime - 0.5) && currentTime <= (endTime + 0.3)) {
                if (lastTriggeredRecap !== index) {
                    lastTriggeredRecap = index;
                    handleRecapPause();
                }
            }
        }
    });
}

function handleRecapPause() {
    const iframe = document.getElementById('youtubePlayer');
    
    // Pause the video
    iframe.contentWindow.postMessage(JSON.stringify({
        "event": "command",
        "func": "pauseVideo"
    }), "*");

    // Alert the user
    setTimeout(() => {
        if (confirm("Recap complete! Do you want to continue to the next part?")) {
            iframe.contentWindow.postMessage(JSON.stringify({
                "event": "command",
                "func": "playVideo"
            }), "*");
        }
    }, 200);
}

window.fetchLectureData = startMonitoring;