// frontend\public\content.js
// Check if the namespace exists to prevent redeclaration
if (typeof window.TweetPCContent === 'undefined') {
  window.TweetPCContent = {
    // Content extraction strategies
    strategies: {
      // Semantic element detection
      semantic: () => {
        const elements = document.querySelectorAll('article, main, [role="main"]');
        return Array.from(elements).map(el => ({
          element: el,
          score: 10,
          content: el.textContent.trim()
        }));
      },

      // Common content class patterns
      classPatterns: () => {
        const patterns = ['content', 'article', 'post', 'entry'];
        const selector = patterns.map(p => `[class*="${p}"]`).join(',');
        const elements = document.querySelectorAll(selector);
        return Array.from(elements).map(el => ({
          element: el,
          score: 8,
          content: el.textContent.trim()
        }));
      },

      // Text density analysis
      textDensity: () => {
        const blocks = document.querySelectorAll('div, section');
        return Array.from(blocks).map(el => {
          const text = el.textContent.trim();
          const density = text.length / el.innerHTML.length;
          return {
            element: el,
            score: density * 5,
            content: text
          };
        }).filter(item => item.score > 0.3);
      },

      // Largest content block
      largestBlock: () => {
        const blocks = document.querySelectorAll('div, section');
        return Array.from(blocks).map(el => ({
          element: el,
          score: el.textContent.trim().length / 100,
          content: el.textContent.trim()
        })).filter(item => item.score > 1);
      }
    },

    // Content processing utilities
    utils: {
      // Clean and format content
      cleanContent: (text, structure = 'auto') => {
        const lines = text.split('\n');
        const formattedLines = lines.map(line => {
          line = line.trim();
          if (line.match(/^h[1-6]\./i)) {
            const level = line.match(/^h([1-6])\./);
            return `${'#'.repeat(parseInt(level[1]))} ${line.substring(3)}`;
          }
          return line;
        });

        return formattedLines
          .join('\n')
          .replace(/\s+/g, ' ')
          .replace(/\n\s*\n/g, '\n\n')
          .trim();
      },

      // Validate content length
      isValidContent: (text) => {
        const minLength = 100;
        return text.length >= minLength;
      },

      // Remove duplicate content
      removeDuplicates: (items) => {
        const seen = new Set();
        return items.filter(item => {
          const hash = item.content.slice(0, 100);
          if (seen.has(hash)) return false;
          seen.add(hash);
          return true;
        });
      }
    },

    // Main extraction functions
    extractFullPage: async function() {
      try {
        let results = [];
        let contentStructure = [];

        // Apply all strategies with structure preservation
        for (const [name, strategy] of Object.entries(this.strategies)) {
          const items = strategy();

          // Analyze content structure
          items.forEach(item => {
            const headings = Array.from(item.element.querySelectorAll('h1, h2, h3, h4, h5, h6'));
            const paragraphs = Array.from(item.element.querySelectorAll('p','span'));

            contentStructure.push({
              headings: headings.map(h => `h${h.tagName[1]}.${h.textContent}`),
              paragraphs: paragraphs.map(p => p.textContent.trim()),
              score: item.score
            });
          });

          results.push(...items);
        }

        // Process results
        results = this.utils.removeDuplicates(results);
        results.sort((a, b) => b.score - a.score);

        // Take the best result and its structure
        const bestResult = results[0];
        if (!bestResult) {
          throw new Error('No valid content found');
        }

        const bestStructure = contentStructure[0];
        const formattedContent = bestStructure.headings.concat(bestStructure.paragraphs).join('\n\n');

        return {
          success: true,
          content: this.utils.cleanContent(formattedContent, 'structured')
        };
      } catch (error) {
        // console.error('Full page extraction error:', error);
        return {
          success: false,
          error: error.message
        };
      }
    },

    extractCurrentView: async function() {
      try {
        // Ensure html2canvas is available
        if (typeof html2canvas === 'undefined') {
          throw new Error('html2canvas library is not loaded');
        }

        // Create a canvas element to capture the viewport
        const viewportWidth = window.innerWidth;
        const viewportHeight = window.innerHeight;

        // Use html2canvas to capture the current viewport
        const canvas = await html2canvas(document.documentElement, {
          width: viewportWidth,
          height: viewportHeight,
          scrollX: window.scrollX,
          scrollY: window.scrollY,
          windowWidth: viewportWidth,
          windowHeight: viewportHeight,
          logging: false,
          useCORS: true
        });

        // Convert canvas to base64 image
        const screenshot = canvas.toDataURL('image/png');

        // Extract text content directly from visible elements
        const visibleText = Array.from(document.querySelectorAll('h1, h2, h3, h4, h5, h6, p, article, section'))
          .filter(el => {
            const rect = el.getBoundingClientRect();
            return rect.top >= 0 && rect.bottom <= window.innerHeight;
          })
          .map(el => el.textContent.trim())
          .filter(text => text.length > 0)
          .join('\n\n');

        // Clean and structure the extracted text
        const cleanedText = this.utils.cleanContent(visibleText, 'structured');

        // Ensure we have valid content
        if (!cleanedText || cleanedText.trim().length === 0) {
          throw new Error('No valid content could be extracted');
        }

        return {
          success: true,
          content: cleanedText
        };
      } catch (error) {
        // console.error('Current view extraction error:', error);
        return {
          success: false,
          error: error.message
        };
      }
    }
  };

  // Message listener
  chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'ping') {
      sendResponse({ success: true });
      return true;
    } else if (request.action === 'extractFullPage') {
      window.TweetPCContent.extractFullPage().then(sendResponse);
      return true;
    } else if (request.action === 'extractCurrentView') {
      window.TweetPCContent.extractCurrentView().then(sendResponse);
      return true;
    }
  });
}
