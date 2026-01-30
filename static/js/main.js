document.addEventListener('DOMContentLoaded', () => {
    const feedContainer = document.getElementById('feed');
    const template = document.getElementById('event-card-template');

    // Poll every 15 seconds (15000 ms)
    const POLL_INTERVAL = 15000;

    async function fetchEvents() {
        try {
            const response = await fetch('/events');
            if (!response.ok) {
                throw new Error('Network response was not ok');
            }
            const events = await response.json();
            renderEvents(events);
        } catch (error) {
            console.error('Error fetching events:', error);
            // Optionally show error state in UI
        }
    }

    function renderEvents(events) {
        if (events.length === 0) {
            feedContainer.innerHTML = '<div class="loading-state"><p>No events yet.</p></div>';
            return;
        }

        // Clear current feed
        feedContainer.innerHTML = '';

        events.forEach(event => {
            const clone = template.content.cloneNode(true);
            const card = clone.querySelector('.event-card');
            const iconContainer = clone.querySelector('.event-icon');
            const messageEl = clone.querySelector('.event-message');
            const timeEl = clone.querySelector('.event-time');

            // Set Icon and Class based on action
            let iconClass = '';
            let typeClass = '';
            let message = '';

            // Helper for Safe HTML (very basic)
            const safe = (str) => {
                const div = document.createElement('div');
                div.textContent = str;
                return div.innerHTML;
            };

            const authorHtml = `<span class="highlight-author">${safe(event.author)}</span>`;
            const fromBranchHtml = event.from_branch ? `<span class="highlight-branch">${safe(event.from_branch)}</span>` : '';
            const toBranchHtml = event.to_branch ? `<span class="highlight-branch">${safe(event.to_branch)}</span>` : '';
            const timestamp = event.timestamp;
            // Note: The timestamp required in the message is already part of the message string in the prompt examples?
            // "Travis pushed to 'staging' on 1st April 2021..."
            // The backend returns "timestamp" formatted string. 
            // So we can construct the message using that.

            if (event.action === 'PUSH') {
                iconClass = 'fa-code-commit';
                typeClass = 'event-type-push';
                // {author} pushed to {to_branch} on {timestamp}
                message = `${authorHtml} pushed to ${toBranchHtml} on ${timestamp}`;
            } else if (event.action === 'PULL_REQUEST') {
                iconClass = 'fa-code-pull-request';
                typeClass = 'event-type-pr';
                // {author} submitted a pull request from {from_branch} to {to_branch} on {timestamp}
                message = `${authorHtml} submitted a pull request from ${fromBranchHtml} to ${toBranchHtml} on ${timestamp}`;
            } else if (event.action === 'MERGE') {
                iconClass = 'fa-code-merge';
                typeClass = 'event-type-merge';
                // {author} merged branch {from_branch} to {to_branch} on {timestamp}
                message = `${authorHtml} merged branch ${fromBranchHtml} to ${toBranchHtml} on ${timestamp}`;
            }

            card.classList.add(typeClass);
            iconContainer.innerHTML = `<i class="fa-solid ${iconClass}"></i>`;
            messageEl.innerHTML = message;
            // The timestamp is effectively in the message, but we can also show "Just now" or relative time in the corner if we want.
            // But the requirement says strictly: "{author} ... on {timestamp}".
            // So I will hide the separate time element or just duplicate/remove it. 
            // Let's keep the time element empty or remove it since it's redundant.
            timeEl.style.display = 'none';

            feedContainer.appendChild(clone);
        });
    }

    // Initial Fetch
    fetchEvents();

    // Set Interval
    setInterval(fetchEvents, POLL_INTERVAL);
});
