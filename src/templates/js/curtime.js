/**
 * curtime.js - JSON Loader Only
 */

async function fetchLectureData() {
    console.log("curtime.js: Attempting to load data.json...");

    try {
        const response = await fetch('data.json');
        
        // Check if the file actually exists
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        
        // Success! Log the data so you can see it in the Inspect Element console
        console.log("curtime.js: Data successfully loaded:", data);
        
        // For now, we just return the data and do nothing else
        return data;

    } catch (error) {
        console.error("curtime.js: Error loading JSON file:", error);
    }
}

// Attach it to the window so your partner can trigger it
window.fetchLectureData = fetchLectureData;

// Automatically try to load it once just for testing
// (You can remove this line once your partner's code is triggering it)
fetchLectureData();