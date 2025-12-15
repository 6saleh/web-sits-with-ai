document.addEventListener('DOMContentLoaded', () => {
    const token = localStorage.getItem('token');
    const createUrlForm = document.getElementById('createUrlForm');
    const originalUrlInput = document.getElementById('originalUrl');
    const originalUrlError = document.getElementById('originalUrlError');
    const createUrlMessage = document.getElementById('createUrlMessage');
    const urlTableBody = document.querySelector('#urlTable tbody');
    const urlListMessage = document.getElementById('urlListMessage');
    const logoutButton = document.getElementById('logoutButton');

    const searchUrlInput = document.getElementById('searchUrl');
    const searchButton = document.getElementById('searchButton');
    const sortBySelect = document.getElementById('sortBy');
    const sortOrderSelect = document.getElementById('sortOrder');
    const prevPageButton = document.getElementById('prevPage');
    const nextPageButton = document.getElementById('nextPage');
    const pageInfoSpan = document.getElementById('pageInfo');

    let currentPage = 1;
    let totalPages = 1;
    const itemsPerPage = 10; // Matches backend default limit

    // Redirect to login if no token on dashboard page
    if (window.location.pathname === '/dashboard' && !token) {
        window.location.href = '/login';
        return; // Stop execution
    }

    // Logout functionality
    if (logoutButton) {
        logoutButton.addEventListener('click', () => {
            localStorage.removeItem('token'); // Clear token
            window.location.href = '/login'; // Redirect to login
        });
    }

    // Function to clear messages and errors
    const clearMessages = (element) => {
        if (element) {
            element.textContent = '';
            element.className = 'message';
        }
    };

    const clearInputError = (element) => {
        if (element) {
            element.textContent = '';
        }
    };

    // Function to fetch and display URLs
    const fetchUserURLs = async () => {
        if (!token) {
            urlListMessage.textContent = "Please log in to view your URLs.";
            urlListMessage.classList.add('error');
            return;
        }

        clearMessages(urlListMessage);
        urlTableBody.innerHTML = '<tr><td colspan="5" style="text-align: center;">Loading URLs...</td></tr>';

        const search = searchUrlInput.value.trim();
        const sortBy = sortBySelect.value;
        const sortOrder = sortOrderSelect.value;

        const queryParams = new URLSearchParams({
            page: currentPage,
            limit: itemsPerPage,
            search: search,
            sort_by: sortBy,
            sort_order: sortOrder,
        }).toString();

        try {
            const response = await fetch(`/api/user/urls?${queryParams}`, {
                method: 'GET',
                headers: {
                    'Authorization': `Bearer ${token}`,
                    'Content-Type': 'application/json',
                },
            });

            const data = await response.json();

            if (response.ok) {
                urlTableBody.innerHTML = ''; // Clear existing rows
                if (data.urls && data.urls.length > 0) {
                    data.urls.forEach(url => {
                        const row = urlTableBody.insertRow();
                        // Add data-label for responsive table on mobile
                        row.insertCell().innerHTML = `<a href="${url.short_url}" target="_blank">${url.short_url}</a>`;
                        row.cells[0].setAttribute('data-label', 'Short URL');

                        row.insertCell().textContent = url.original_url;
                        row.cells[1].setAttribute('data-label', 'Original URL');

                        row.insertCell().textContent = url.clicks;
                        row.cells[2].setAttribute('data-label', 'Clicks');

                        row.insertCell().textContent = new Date(url.created_at).toLocaleString();
                        row.cells[3].setAttribute('data-label', 'Created At');

                        const actionsCell = row.insertCell();
                        actionsCell.classList.add('action-buttons');
                        actionsCell.setAttribute('data-label', 'Actions');

                        const deleteButton = document.createElement('button');
                        deleteButton.textContent = 'Delete';
                        deleteButton.classList.add('delete-button');
                        deleteButton.addEventListener('click', () => confirmDelete(url.short_code));
                        actionsCell.appendChild(deleteButton);
                    });
                    urlListMessage.textContent = '';
                } else {
                    urlListMessage.textContent = "You haven't shortened any URLs yet, or no results found for your search/filters.";
                    urlListMessage.classList.add('info'); // Custom class for informational messages
                }

                // Update pagination info
                totalPages = data.total_pages || 1;
                currentPage = data.page || 1;
                pageInfoSpan.textContent = `Page ${currentPage} of ${totalPages}`;
                prevPageButton.disabled = currentPage <= 1;
                nextPageButton.disabled = currentPage >= totalPages;

            } else {
                urlListMessage.textContent = data.error || 'Failed to fetch URLs.';
                urlListMessage.classList.add('error');
                // If unauthorized, token might be expired, redirect to login
                if (response.status === 401) {
                    setTimeout(() => { window.location.href = '/login'; }, 1500);
                }
            }
        } catch (error) {
            console.error('Error fetching URLs:', error);
            urlListMessage.textContent = 'An error occurred while fetching URLs.';
            urlListMessage.classList.add('error');
        }
    };

    // Function to handle URL creation
    if (createUrlForm) {
        createUrlForm.addEventListener('submit', async function(event) {
            event.preventDefault();
            clearMessages(createUrlMessage);
            clearInputError(originalUrlError);

            const originalUrl = originalUrlInput.value.trim();

            // Basic client-side URL validation
            if (!originalUrl.startsWith('http://') && !originalUrl.startsWith('https://')) {
                originalUrlError.textContent = 'URL must start with http:// or https://';
                createUrlMessage.textContent = 'Please fix the URL format.';
                createUrlMessage.classList.add('error');
                return;
            }

            if (!token) {
                createUrlMessage.textContent = "Please log in to shorten URLs.";
                createUrlMessage.classList.add('error');
                return;
            }

            try {
                const response = await fetch('/api/shorten', {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ url: originalUrl }),
                });

                const data = await response.json();

                if (response.ok) {
                    createUrlMessage.textContent = `Short URL created: ${data.short_url}`;
                    createUrlMessage.classList.add('success');
                    originalUrlInput.value = ''; // Clear input
                    currentPage = 1; // Reset to first page to see new URL
                    fetchUserURLs(); // Refresh the list of URLs
                } else {
                    createUrlMessage.textContent = data.error || 'Failed to create short URL.';
                    createUrlMessage.classList.add('error');
                    if (response.status === 401) {
                        setTimeout(() => { window.location.href = '/login'; }, 1500);
                    }
                }
            } catch (error) {
                console.error('Error creating short URL:', error);
                createUrlMessage.textContent = 'An unexpected error occurred. Please try again.';
                createUrlMessage.classList.add('error');
            }
        });
    }

    // Function to confirm and handle URL deletion
    const confirmDelete = (shortCode) => {
        const isConfirmed = window.confirm(`Are you sure you want to delete the URL with code: ${shortCode}? This action cannot be undone.`);
        if (isConfirmed) {
            deleteURL(shortCode);
        }
    };

    const deleteURL = async (shortCode) => {
        if (!token) {
            urlListMessage.textContent = "You must be logged in to delete URLs.";
            urlListMessage.classList.add('error');
            setTimeout(() => { window.location.href = '/login'; }, 1500);
            return;
        }

        try {
            const response = await fetch(`/api/urls/${shortCode}`, {
                method: 'DELETE',
                headers: {
                    'Authorization': `Bearer ${token}`,
                },
            });

            const data = await response.json();

            if (response.ok) {
                alert(data.message); // Use alert for simplicity, a custom modal would be better
                fetchUserURLs(); // Refresh the list
            } else {
                alert(data.error || 'Failed to delete URL.');
                 if (response.status === 401) {
                    setTimeout(() => { window.location.href = '/login'; }, 1500);
                }
            }
        } catch (error) {
            console.error('Error deleting URL:', error);
            alert('An unexpected error occurred while deleting the URL.');
        }
    };

    // Pagination event listeners
    prevPageButton.addEventListener('click', () => {
        if (currentPage > 1) {
            currentPage--;
            fetchUserURLs();
        }
    });

    nextPageButton.addEventListener('click', () => {
        if (currentPage < totalPages) {
            currentPage++;
            fetchUserURLs();
        }
    });

    // Search and Sort event listeners
    searchButton.addEventListener('click', () => {
        currentPage = 1; // Reset to first page on new search
        fetchUserURLs();
    });

    sortBySelect.addEventListener('change', () => {
        currentPage = 1; // Reset to first page on new sort
        fetchUserURLs();
    });

    sortOrderSelect.addEventListener('change', () => {
        currentPage = 1; // Reset to first page on new sort
        fetchUserURLs();
    });

    // Initial fetch of URLs when dashboard loads
    if (window.location.pathname === '/dashboard') {
        fetchUserURLs();
    }
});

