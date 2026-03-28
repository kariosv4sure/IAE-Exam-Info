// Wait for DOM to load
document.addEventListener('DOMContentLoaded', function() {
    
    // ==================== MOBILE MENU ====================
    const hamburger = document.querySelector('.hamburger');
    const navLinks = document.querySelector('.nav-links');
    
    if (hamburger && navLinks) {
        hamburger.addEventListener('click', function() {
            navLinks.classList.toggle('active');
            hamburger.classList.toggle('active');
        });
    }
    
    // ==================== FLASH MESSAGES ====================
    // Auto-hide flash messages after 5 seconds
    setTimeout(function() {
        const alerts = document.querySelectorAll('.alert');
        alerts.forEach(alert => {
            alert.style.transition = 'opacity 0.3s';
            alert.style.opacity = '0';
            setTimeout(() => {
                if (alert.parentElement) alert.remove();
            }, 300);
        });
    }, 5000);
    
    // Close flash messages manually
    const closeButtons = document.querySelectorAll('.close-btn');
    closeButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            this.parentElement.style.transition = 'opacity 0.3s';
            this.parentElement.style.opacity = '0';
            setTimeout(() => {
                if (this.parentElement) this.parentElement.remove();
            }, 300);
        });
    });
    
    // ==================== CATEGORY FILTER ====================
    const categoryBtns = document.querySelectorAll('.category-btn');
    const currentUrl = new URL(window.location.href);
    
    categoryBtns.forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const categoryId = this.getAttribute('data-category-id');
            
            // Update active state
            categoryBtns.forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            
            // Redirect with category filter
            if (categoryId) {
                window.location.href = `/?category=${categoryId}`;
            } else {
                window.location.href = '/';
            }
        });
        
        // Set active state based on URL
        const categoryId = btn.getAttribute('data-category-id');
        if (currentUrl.searchParams.get('category') === categoryId) {
            btn.classList.add('active');
        }
    });
    
    // ==================== REACTIONS ====================
    const reactionBtns = document.querySelectorAll('.reaction-btn');
    reactionBtns.forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const form = this.closest('form');
            if (form) {
                // Add loading state
                this.style.opacity = '0.5';
                this.style.pointerEvents = 'none';
                form.submit();
            }
        });
    });
    
    // ==================== CONTACT FORM (User Dashboard) ====================
    const contactForm = document.getElementById('contactForm');
    if (contactForm) {
        contactForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const name = document.getElementById('name').value;
            const email = document.getElementById('email').value;
            const message = document.getElementById('message').value;
            const submitBtn = this.querySelector('button[type="submit"]');
            
            if (!name || !email || !message) {
                showFlashMessage('Please fill in all fields', 'danger');
                return;
            }
            
            // Show loading state
            const originalText = submitBtn.textContent;
            submitBtn.textContent = 'Opening WhatsApp...';
            submitBtn.disabled = true;
            
            try {
                const response = await fetch('/contact-admin', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                    },
                    body: new URLSearchParams({
                        name: name,
                        email: email,
                        message: message
                    })
                });
                
                const data = await response.json();
                
                if (data.whatsapp_url) {
                    window.open(data.whatsapp_url, '_blank');
                    showFlashMessage('Opening WhatsApp chat with admin!', 'success');
                    
                    // Clear form
                    document.getElementById('name').value = '';
                    document.getElementById('email').value = '';
                    document.getElementById('message').value = '';
                } else {
                    showFlashMessage('Error opening WhatsApp', 'danger');
                }
            } catch (error) {
                console.error('Error:', error);
                showFlashMessage('Something went wrong. Please try again.', 'danger');
            } finally {
                submitBtn.textContent = originalText;
                submitBtn.disabled = false;
            }
        });
    }
    
    // ==================== COMMENT FORM ====================
    const commentForm = document.getElementById('commentForm');
    if (commentForm) {
        commentForm.addEventListener('submit', function(e) {
            const content = document.getElementById('commentContent');
            if (!content.value.trim()) {
                e.preventDefault();
                showFlashMessage('Please enter a comment', 'danger');
            }
        });
    }
    
    // ==================== POST CREATION FORM (Admin) ====================
    const postForm = document.getElementById('postForm');
    if (postForm) {
        postForm.addEventListener('submit', function(e) {
            const title = document.getElementById('title');
            const content = document.getElementById('content');
            
            if (!title.value.trim()) {
                e.preventDefault();
                showFlashMessage('Please enter a post title', 'danger');
                title.focus();
                return;
            }
            
            if (!content.value.trim()) {
                e.preventDefault();
                showFlashMessage('Please enter post content', 'danger');
                content.focus();
                return;
            }
        });
    }
    
    // ==================== FILE UPLOAD PREVIEW ====================
    const fileInput = document.getElementById('media_files');
    if (fileInput) {
        fileInput.addEventListener('change', function(e) {
            const previewContainer = document.getElementById('filePreview');
            if (!previewContainer) return;
            
            previewContainer.innerHTML = '';
            const files = Array.from(this.files);
            
            files.forEach(file => {
                const previewItem = document.createElement('div');
                previewItem.className = 'preview-item';
                
                const fileName = document.createElement('span');
                fileName.textContent = file.name;
                
                const fileSize = document.createElement('small');
                const sizeInKB = (file.size / 1024).toFixed(2);
                fileSize.textContent = ` (${sizeInKB} KB)`;
                
                const removeBtn = document.createElement('button');
                removeBtn.textContent = '✖';
                removeBtn.className = 'remove-file';
                removeBtn.onclick = function() {
                    previewItem.remove();
                    // Note: Can't easily remove from FileList, but at least UI updates
                };
                
                previewItem.appendChild(fileName);
                previewItem.appendChild(fileSize);
                previewItem.appendChild(removeBtn);
                previewContainer.appendChild(previewItem);
            });
        });
    }
    
    // ==================== DELETE CONFIRMATION ====================
    const deleteButtons = document.querySelectorAll('.delete-confirm');
    deleteButtons.forEach(btn => {
        btn.addEventListener('click', function(e) {
            if (!confirm('Are you sure you want to delete this? This action cannot be undone.')) {
                e.preventDefault();
            }
        });
    });
    
    // ==================== SEARCH FUNCTIONALITY (if needed) ====================
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        searchInput.addEventListener('keyup', function(e) {
            const searchTerm = this.value.toLowerCase();
            const posts = document.querySelectorAll('.post-card');
            
            posts.forEach(post => {
                const title = post.querySelector('h3 a')?.textContent.toLowerCase() || '';
                const content = post.querySelector('.post-excerpt')?.textContent.toLowerCase() || '';
                
                if (title.includes(searchTerm) || content.includes(searchTerm)) {
                    post.style.display = 'block';
                } else {
                    post.style.display = 'none';
                }
            });
        });
    }
    
    // ==================== BACK TO TOP BUTTON ====================
    const backToTop = document.getElementById('backToTop');
    if (backToTop) {
        window.addEventListener('scroll', function() {
            if (window.pageYOffset > 300) {
                backToTop.style.display = 'block';
            } else {
                backToTop.style.display = 'none';
            }
        });
        
        backToTop.addEventListener('click', function() {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }
    
    // ==================== SMOOTH SCROLL ====================
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            if (href !== '#') {
                const target = document.querySelector(href);
                if (target) {
                    e.preventDefault();
                    target.scrollIntoView({ behavior: 'smooth' });
                }
            }
        });
    });
    
    // ==================== IMAGE LIGHTBOX (Optional) ====================
    const images = document.querySelectorAll('.post-media img');
    images.forEach(img => {
        img.addEventListener('click', function() {
            const modal = document.createElement('div');
            modal.className = 'lightbox-modal';
            modal.style.cssText = `
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: rgba(0,0,0,0.9);
                display: flex;
                justify-content: center;
                align-items: center;
                z-index: 2000;
                cursor: pointer;
            `;
            
            const imgClone = document.createElement('img');
            imgClone.src = this.src;
            imgClone.style.maxWidth = '90%';
            imgClone.style.maxHeight = '90%';
            
            modal.appendChild(imgClone);
            document.body.appendChild(modal);
            
            modal.addEventListener('click', function() {
                modal.remove();
            });
        });
    });
});

// ==================== HELPER FUNCTION: Show Flash Message ====================
function showFlashMessage(message, category = 'info') {
    const flashContainer = document.querySelector('.flash-messages') || createFlashContainer();
    
    const alert = document.createElement('div');
    alert.className = `alert alert-${category}`;
    alert.innerHTML = `
        ${message}
        <span class="close-btn">&times;</span>
    `;
    
    flashContainer.appendChild(alert);
    
    // Add close functionality
    alert.querySelector('.close-btn').addEventListener('click', function() {
        alert.style.opacity = '0';
        setTimeout(() => alert.remove(), 300);
    });
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (alert.parentElement) {
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 300);
        }
    }, 5000);
}

// ==================== HELPER FUNCTION: Create Flash Container ====================
function createFlashContainer() {
    const container = document.createElement('div');
    container.className = 'flash-messages';
    document.body.insertBefore(container, document.body.firstChild);
    return container;
}

// ==================== HELPER FUNCTION: Format Date ====================
function formatDate(dateString) {
    const options = { year: 'numeric', month: 'long', day: 'numeric' };
    return new Date(dateString).toLocaleDateString(undefined, options);
}

// ==================== HELPER FUNCTION: Truncate Text ====================
function truncateText(text, maxLength = 150) {
    if (text.length <= maxLength) return text;
    return text.substr(0, text.lastIndexOf(' ', maxLength)) + '...';
}

// ==================== REACTION PICKER (For better UX) ====================
class ReactionPicker {
    constructor(container) {
        this.container = container;
        this.reactions = ['👍', '❤️', '😎', '🔥', '🙏'];
        this.init();
    }
    
    init() {
        if (!this.container) return;
        
        this.container.addEventListener('click', (e) => {
            const btn = e.target.closest('.reaction-trigger');
            if (btn) {
                this.showPicker(btn);
            }
        });
    }
    
    showPicker(trigger) {
        // Remove existing picker
        const existing = document.querySelector('.reaction-picker');
        if (existing) existing.remove();
        
        const picker = document.createElement('div');
        picker.className = 'reaction-picker';
        picker.style.cssText = `
            position: absolute;
            background: white;
            border-radius: 30px;
            padding: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
            display: flex;
            gap: 8px;
            z-index: 1000;
        `;
        
        this.reactions.forEach(emoji => {
            const btn = document.createElement('button');
            btn.textContent = emoji;
            btn.style.cssText = `
                font-size: 1.5rem;
                background: none;
                border: none;
                cursor: pointer;
                padding: 5px;
                transition: transform 0.2s;
            `;
            
            btn.onmouseenter = () => btn.style.transform = 'scale(1.2)';
            btn.onmouseleave = () => btn.style.transform = 'scale(1)';
            
            btn.onclick = () => {
                const form = trigger.closest('form');
                if (form) {
                    const emojiInput = form.querySelector('input[name="emoji"]');
                    if (emojiInput) emojiInput.value = emoji;
                    form.submit();
                }
                picker.remove();
            };
            
            picker.appendChild(btn);
        });
        
        const rect = trigger.getBoundingClientRect();
        picker.style.position = 'fixed';
        picker.style.top = `${rect.bottom + 5}px`;
        picker.style.left = `${rect.left}px`;
        
        document.body.appendChild(picker);
        
        // Close picker when clicking outside
        setTimeout(() => {
            document.addEventListener('click', function closePicker(e) {
                if (!picker.contains(e.target) && e.target !== trigger) {
                    picker.remove();
                    document.removeEventListener('click', closePicker);
                }
            });
        }, 0);
    }
}

// Initialize reaction picker
document.addEventListener('DOMContentLoaded', () => {
    const reactionTriggers = document.querySelectorAll('.reaction-trigger');
    reactionTriggers.forEach(trigger => {
        new ReactionPicker(trigger.parentElement);
    });
});
