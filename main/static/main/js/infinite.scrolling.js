(() => {
    const viewport = document.querySelector('.infinite-trigger');
    const rows = viewport?.querySelector('.infinite-container');
    if (!rows || !document.querySelector('.infinite-more-link')) return;

    new Waypoint.Infinite({
        element: rows,
        context: viewport,
        offset: 'bottom-in-view',
    });

    // Recheck the last row when filters wrap, the sidebar moves or rows reflow.
    if ('ResizeObserver' in window) {
        const observer = new ResizeObserver(() => Waypoint.refreshAll());
        observer.observe(viewport);
        observer.observe(rows);
    }
})();
