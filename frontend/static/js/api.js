class PluginAPI {
    static baseURL = window.location.origin;
    static backendURL = 'http://localhost:8000';

    static async request(url, options = {}) {
        try {
            const response = await fetch(url, {
                headers: {
                    'Content-Type': 'application/json',
                    ...options.headers
                },
                ...options
            });

            if (!response.ok) {
                const error = await response.json().catch(() => ({ message: response.statusText }));
                throw new Error(error.message || `HTTP ${response.status}`);
            }

            return await response.json();
        } catch (error) {
            console.error('API请求失败:', error);
            throw error;
        }
    }

    // MinIO插件管理
    static async getMinIOPlugins() {
        return await this.request(`${this.baseURL}/api/plugins/minio/list`);
    }

    static async getPluginDownloadUrl(filename) {
        return await this.request(`${this.baseURL}/api/plugins/minio/download-url/${encodeURIComponent(filename)}`);
    }

    static async getInstalledPlugins() {
        return await this.request(`${this.baseURL}/api/plugins/installed/list`);
    }

    static async installPlugin(filename, force = true) {
        return await this.request(`${this.baseURL}/api/plugins/install`, {
            method: 'POST',
            body: JSON.stringify({ filename, force })
        });
    }

    static async installPluginAsync(filename, force = true) {
        return await this.request(`${this.baseURL}/api/plugins/install/async`, {
            method: 'POST',
            body: JSON.stringify({ filename, force })
        });
    }

    static async batchInstallPlugins(plugins, force = true) {
        return await this.request(`${this.baseURL}/api/plugins/install/batch`, {
            method: 'POST',
            body: JSON.stringify({ plugins, force })
        });
    }

    static async getInstallStatus(jobId) {
        return await this.request(`${this.baseURL}/api/plugins/install/status/${jobId}`);
    }

    static async deletePlugin(pkg, version) {
        return await this.request(`${this.baseURL}/api/plugins/delete`, {
            method: 'POST',
            body: JSON.stringify({ pkg, version })
        });
    }

    static async getPluginMetadata(pkg, version) {
        return await this.request(`${this.baseURL}/api/plugins/metadata`, {
            method: 'POST',
            body: JSON.stringify({ pkg, version })
        });
    }

    static async getSystemStatus() {
        return await this.request(`${this.baseURL}/api/plugins/system/status`);
    }

    // 直接调用后端API
    static async ping() {
        return await this.request(`${this.backendURL}/ping`);
    }

    static async runPluginTool(pkg, version, plugin, tool, input = {}, cfg = null, stream = false) {
        return await this.request(`${this.backendURL}/v1/RunPluginTool`, {
            method: 'POST',
            body: JSON.stringify({ pkg, version, plugin, tool, input, cfg, stream })
        });
    }

    static async getPluginIcon(pkg, version, plugin) {
        return await this.request(`${this.backendURL}/v1/GetPluginIcon`, {
            method: 'POST',
            body: JSON.stringify({ pkg, version, plugin })
        });
    }
}