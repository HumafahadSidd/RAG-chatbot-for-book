/**
 * Integration file for embedding the RAG Chatbot into a Docusaurus site
 */

// Function to initialize the chatbot on a Docusaurus site
function initializeChatbot(options = {}) {
  // Default options
  const defaultOptions = {
    containerId: 'chatbot-container',
    position: 'bottom-right', // Position of the chatbot widget
    showOnPages: 'all', // Which pages to show the chatbot on
    docusaurusConfig: window.DOCUSAURUS_CONFIG || {},
    ...options
  };

  // Create the chatbot container element
  const chatbotContainer = document.createElement('div');
  chatbotContainer.id = defaultOptions.containerId;
  chatbotContainer.className = 'rag-chatbot-widget';
  
  // Apply positioning styles
  Object.assign(chatbotContainer.style, {
    position: 'fixed',
    bottom: '20px',
    right: '20px',
    zIndex: '1000',
    width: '400px',
    height: '600px',
    boxShadow: '0 4px 12px rgba(0, 0, 0, 0.15)',
    borderRadius: '8px',
    display: 'flex',
    flexDirection: 'column'
  });

  // Add the chatbot container to the page
  document.body.appendChild(chatbotContainer);

  // Dynamically load the React chat component
  loadReactApp(chatbotContainer.id);

  // Add a toggle button to show/hide the chatbot
  createToggleButton(chatbotContainer, defaultOptions);
}

// Function to load the React app into the container
function loadReactApp(containerId) {
  // This would typically use React's render function to mount the ChatInterface
  // Since this is a browser integration script, we'll just note what needs to happen
  
  console.log(`Chatbot container created with ID: ${containerId}`);
  console.log('To complete integration, mount the React ChatInterface component to this container.');
  console.log('Example: ReactDOM.render(<ChatInterface />, document.getElementById(containerId));');
}

// Function to create a toggle button for the chatbot
function createToggleButton(container, options) {
  const toggleButton = document.createElement('button');
  toggleButton.innerHTML = '💬';
  toggleButton.className = 'chatbot-toggle-button';
  
  Object.assign(toggleButton.style, {
    position: 'absolute',
    top: '-40px',
    right: '0',
    width: '40px',
    height: '40px',
    borderRadius: '50%',
    backgroundColor: '#007bff',
    color: 'white',
    border: 'none',
    fontSize: '20px',
    cursor: 'pointer',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    boxShadow: '0 2px 6px rgba(0, 0, 0, 0.2)'
  });
  
  // Toggle visibility of the chatbot
  let isVisible = true;
  toggleButton.onclick = () => {
    isVisible = !isVisible;
    container.style.display = isVisible ? 'flex' : 'none';
    toggleButton.innerHTML = isVisible ? '💬' : '💬';
  };
  
  container.appendChild(toggleButton);
}

// Function to detect if the current page should show the chatbot
function shouldShowChatbot(options) {
  if (options.showOnPages === 'all') {
    return true;
  }
  
  if (Array.isArray(options.showOnPages)) {
    const currentPath = window.location.pathname;
    return options.showOnPages.some(path => {
      if (typeof path === 'string') {
        return currentPath.includes(path);
      } else if (path instanceof RegExp) {
        return path.test(currentPath);
      }
      return false;
    });
  }
  
  return false;
}

// Initialize the chatbot when DOM is loaded
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => {
    if (shouldShowChatbot()) {
      initializeChatbot();
    }
  });
} else {
  if (shouldShowChatbot()) {
    initializeChatbot();
  }
}

export { initializeChatbot, shouldShowChatbot };