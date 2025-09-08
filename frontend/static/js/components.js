// 可复用UI组件

class UIComponents {
    static createNotification(message, type = 'info', duration = 5000) {
        const notification = document.createElement('div');
        notification.className = `fixed top-4 right-4 p-4 rounded-lg shadow-lg z-50 ${this.getNotificationClass(type)}`;
        notification.innerHTML = `
            <div class="flex items-center gap-3">
                <div class="flex-shrink-0">
                    ${this.getNotificationIcon(type)}
                </div>
                <div class="flex-1">
                    <p class="text-sm font-medium">${message}</p>
                </div>
                <button onclick="this.parentElement.parentElement.remove()" class="flex-shrink-0 text-white hover:text-gray-300">
                    ✕
                </button>
            </div>
        `;
        
        document.body.appendChild(notification);
        
        if (duration > 0) {
            setTimeout(() => {
                if (notification.parentElement) {
                    notification.remove();
                }
            }, duration);
        }
        
        return notification;
    }

    static getNotificationClass(type) {
        const classes = {
            info: 'bg-blue-600 text-white',
            success: 'bg-green-600 text-white', 
            warning: 'bg-yellow-600 text-white',
            error: 'bg-red-600 text-white'
        };
        return classes[type] || classes.info;
    }

    static getNotificationIcon(type) {
        const icons = {
            info: '📘',
            success: '✅',
            warning: '⚠️',
            error: '❌'
        };
        return icons[type] || icons.info;
    }

    static createModal(title, content, actions = []) {
        const modal = document.createElement('div');
        modal.className = 'fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50';
        modal.innerHTML = `
            <div class="bg-card rounded-lg p-6 max-w-md w-full mx-4">
                <div class="flex justify-between items-center mb-4">
                    <h3 class="text-xl font-bold">${title}</h3>
                    <button onclick="this.closest('.fixed').remove()" class="text-secondary hover:text-primary">✕</button>
                </div>
                <div class="mb-6">
                    ${content}
                </div>
                <div class="flex gap-2 justify-end">
                    ${actions.map(action => `
                        <button onclick="${action.onclick}" class="btn ${action.class || 'btn-secondary'}">
                            ${action.text}
                        </button>
                    `).join('')}
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        return modal;
    }

    static createLoadingSpinner(text = '加载中...') {
        return `
            <div class="flex items-center justify-center gap-2">
                <div class="animate-pulse">⚡</div>
                <span>${text}</span>
            </div>
        `;
    }

    static createProgressBar(progress, text = '') {
        return `
            <div class="w-full">
                <div class="flex justify-between text-sm mb-1">
                    <span>${text}</span>
                    <span>${progress}%</span>
                </div>
                <div class="w-full bg-secondary rounded-full h-2">
                    <div class="bg-gradient h-2 rounded-full transition-all duration-300" style="width: ${progress}%"></div>
                </div>
            </div>
        `;
    }

    static createPluginCard(plugin) {
        const statusClass = plugin.status === 'installed' ? 'status-online' : 'status-offline';
        const statusText = plugin.status === 'installed' ? '已安装' : '未安装';
        
        return `
            <div class="card">
                <div class="flex justify-between items-start mb-4">
                    <div class="flex items-center gap-3">
                        <div class="w-12 h-12 bg-gradient rounded-lg flex items-center justify-center">
                            🔌
                        </div>
                        <div>
                            <h3 class="text-lg font-bold">${plugin.name}</h3>
                            <p class="text-secondary text-sm">v${plugin.version}</p>
                        </div>
                    </div>
                    <span class="px-2 py-1 rounded text-xs ${statusClass}">${statusText}</span>
                </div>
                
                <p class="text-secondary mb-4 line-clamp-2">${plugin.description || '暂无描述'}</p>
                
                <div class="flex gap-2">
                    ${plugin.status === 'installed' ? 
                        `<button onclick="deletePlugin('${plugin.name}', '${plugin.version}')" class="btn btn-danger">删除</button>` :
                        `<button onclick="installPlugin('${plugin.filename}')" class="btn btn-primary">安装</button>`
                    }
                    <button onclick="viewPluginDetail('${plugin.name}', '${plugin.version}')" class="btn btn-secondary">详情</button>
                </div>
            </div>
        `;
    }

    static createStatusIndicator(status, text) {
        const statusClasses = {
            online: 'status-online',
            offline: 'status-offline', 
            loading: 'status-loading'
        };
        
        const statusIcons = {
            online: '🟢',
            offline: '🔴',
            loading: '🟡'
        };
        
        return `
            <div class="flex items-center gap-2">
                <span class="${statusClasses[status]}">${statusIcons[status]}</span>
                <span>${text}</span>
            </div>
        `;
    }

    static formatFileSize(bytes) {
        const sizes = ['B', 'KB', 'MB', 'GB'];
        if (bytes === 0) return '0 B';
        const i = Math.floor(Math.log(bytes) / Math.log(1024));
        return Math.round(bytes / Math.pow(1024, i) * 100) / 100 + ' ' + sizes[i];
    }

    static formatDate(dateString) {
        return new Date(dateString).toLocaleString('zh-CN');
    }
}