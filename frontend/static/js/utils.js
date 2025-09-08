// 工具函数

class Utils {
    static debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }

    static async retry(fn, maxRetries = 3, delay = 1000) {
        let lastError;
        
        for (let i = 0; i <= maxRetries; i++) {
            try {
                return await fn();
            } catch (error) {
                lastError = error;
                if (i < maxRetries) {
                    await this.sleep(delay);
                    delay *= 2; // 指数退避
                }
            }
        }
        
        throw lastError;
    }

    static sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }

    static parsePluginName(filename) {
        // 解析插件文件名: hiagent_plugin_bingsearch-0.2.1-py3-none-any.whl
        const match = filename.match(/^(.+?)-(\d+\.\d+\.\d+)-/);
        if (match) {
            return {
                name: match[1],
                version: match[2],
                displayName: match[1].replace('hiagent_plugin_', '').replace(/_/g, ' ')
            };
        }
        return { name: filename, version: 'unknown', displayName: filename };
    }

    static validatePluginFile(filename) {
        return filename.endsWith('.whl') && filename.includes('hiagent_plugin_');
    }

    static sanitizeHTML(str) {
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }

    static copyToClipboard(text) {
        navigator.clipboard.writeText(text).then(() => {
            UIComponents.createNotification('已复制到剪贴板', 'success', 2000);
        }).catch(() => {
            UIComponents.createNotification('复制失败', 'error', 3000);
        });
    }

    static downloadFile(url, filename) {
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
    }

    static formatPluginCategory(category) {
        const categoryMap = {
            'search': '搜索工具',
            'communication': '通讯工具',
            'productivity': '效率工具',
            'data': '数据处理',
            'ai': 'AI工具',
            'finance': '金融工具',
            'weather': '天气工具',
            'map': '地图工具'
        };
        return categoryMap[category] || category;
    }

    static getPluginIcon(category) {
        const iconMap = {
            'search': '🔍',
            'communication': '💬', 
            'productivity': '⚡',
            'data': '📊',
            'ai': '🤖',
            'finance': '💰',
            'weather': '🌤️',
            'map': '🗺️',
            'default': '🔌'
        };
        return iconMap[category] || iconMap.default;
    }
}