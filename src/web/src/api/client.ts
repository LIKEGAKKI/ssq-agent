import axios from 'axios'
import type { AxiosInstance, AxiosError, InternalAxiosRequestConfig, AxiosResponse } from 'axios'
import { message } from 'ant-design-vue'
import type { ApiResponse } from '@/types'

// 创建 Axios 实例
const apiClient: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api/v1',
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
apiClient.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    // 开发环境显示请求日志
    if (import.meta.env.DEV) {
      console.log(`[API Request] ${config.method?.toUpperCase()} ${config.url}`, config.data)
    }
    return config
  },
  (error: AxiosError) => {
    console.error('[API Request Error]', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
apiClient.interceptors.response.use(
  (response: AxiosResponse<ApiResponse>) => {
    // 开发环境显示响应日志
    if (import.meta.env.DEV) {
      console.log(`[API Response] ${response.config.url}`, response.data)
    }

    // 检查业务状态码
    if (response.data && !response.data.success) {
      const errorMsg = response.data.error_message || response.data.message || '请求失败'
      message.error(errorMsg)
      return Promise.reject(new Error(errorMsg))
    }

    return response.data.data
  },
  (error: AxiosError<ApiResponse>) => {
    // 错误处理
    let errorMsg = '请求失败，请稍后重试'

    if (error.response) {
      const { status, data } = error.response

      switch (status) {
        case 400:
          errorMsg = data?.error_message || '请求参数错误'
          break
        case 404:
          errorMsg = '请求的资源不存在'
          break
        case 500:
          errorMsg = '服务器内部错误'
          break
        case 503:
          errorMsg = '服务暂时不可用'
          break
        default:
          errorMsg = data?.error_message || `请求失败 (${status})`
      }
    } else if (error.request) {
      errorMsg = '网络连接失败，请检查网络设置'
    }

    // 显示错误提示
    message.error(errorMsg)

    console.error('[API Error]', {
      url: error.config?.url,
      method: error.config?.method,
      status: error.response?.status,
      message: errorMsg
    })

    return Promise.reject(error)
  }
)

export default apiClient
