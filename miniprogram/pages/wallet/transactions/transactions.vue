<template>
  <view class="container">
    <!-- 类型筛选 -->
    <view class="filter-section">
      <scroll-view scroll-x class="filter-scroll">
        <view class="filter-list">
          <view 
            class="filter-item" 
            :class="{ active: currentType === '' }"
            @click="changeType('')"
          >
            <text>全部</text>
          </view>
          <view 
            class="filter-item" 
            :class="{ active: currentType === item.value }"
            v-for="item in typeOptions" 
            :key="item.value"
            @click="changeType(item.value)"
          >
            <text>{{ item.label }}</text>
          </view>
        </view>
      </scroll-view>
    </view>

    <!-- 交易列表 -->
    <view class="transaction-section">
      <view 
        class="transaction-item" 
        v-for="item in transactions" 
        :key="item.id"
      >
        <view class="trans-icon" :style="{ backgroundColor: getTypeColor(item.type) + '20' }">
          <text class="icon-text" :style="{ color: getTypeColor(item.type) }">
            {{ getTypeIcon(item.type) }}
          </text>
        </view>
        <view class="trans-info">
          <view class="trans-header">
            <text class="trans-type">{{ item.type_display }}</text>
            <text 
              class="trans-amount" 
              :class="{ 'amount-positive': item.amount > 0, 'amount-negative': item.amount < 0 }"
            >
              {{ item.amount > 0 ? '+' : '' }}{{ formatMoney(item.amount) }}
            </text>
          </view>
          <view class="trans-detail">
            <text class="trans-desc">{{ item.description || '无描述' }}</text>
          </view>
          <view class="trans-footer">
            <text class="trans-time">{{ formatDateTime(item.created_at) }}</text>
            <text class="trans-balance">余额：¥{{ formatMoney(item.balance_after) }}</text>
          </view>
        </view>
      </view>

      <!-- 加载更多 -->
      <view class="load-more" v-if="hasMore">
        <text class="load-text" @click="loadMore">{{ loading ? '加载中...' : '加载更多' }}</text>
      </view>

      <!-- 空状态 -->
      <view class="empty-state" v-if="!loading && transactions.length === 0">
        <text class="empty-icon">📋</text>
        <text class="empty-text">暂无交易记录</text>
      </view>
    </view>
  </view>
</template>

<script>
import walletApi from '@/api/wallet'
import { formatMoney, formatDateTime, getTransactionType, TRANSACTION_TYPE } from '@/utils/index'

export default {
  data() {
    return {
      currentType: '',
      typeOptions: [
        { label: '充值', value: 'recharge' },
        { label: '支付', value: 'payment' },
        { label: '收入', value: 'income' },
        { label: '退款', value: 'refund' },
        { label: '提现', value: 'withdraw' }
      ],
      transactions: [],
      page: 1,
      pageSize: 20,
      hasMore: true,
      loading: false
    }
  },
  onLoad() {
    this.loadTransactions()
  },
  onPullDownRefresh() {
    this.refresh()
  },
  onReachBottom() {
    if (this.hasMore && !this.loading) {
      this.loadMore()
    }
  },
  methods: {
    formatMoney,
    formatDateTime,
    
    getTypeColor(type) {
      const typeInfo = getTransactionType(type)
      return typeInfo.color
    },
    
    getTypeIcon(type) {
      const icons = {
        recharge: '💰',
        payment: '💳',
        income: '📥',
        refund: '↩️',
        withdraw: '📤'
      }
      return icons[type] || '📋'
    },
    
    changeType(type) {
      if (this.currentType === type) return
      this.currentType = type
      this.refresh()
    },
    
    async refresh() {
      this.page = 1
      this.hasMore = true
      this.transactions = []
      await this.loadTransactions()
      uni.stopPullDownRefresh()
    },
    
    async loadMore() {
      if (!this.hasMore || this.loading) return
      this.page++
      await this.loadTransactions()
    },
    
    async loadTransactions() {
      if (this.loading) return
      this.loading = true
      
      try {
        const params = {
          page: this.page,
          page_size: this.pageSize
        }
        
        if (this.currentType) {
          params.type = this.currentType
        }
        
        const res = await walletApi.getTransactions(params)
        
        // 后端返回格式: { code: 0, data: { results: [...], next: ..., previous: ... } }
        if (res.code === 0 && res.data) {
          const data = res.data
          const list = data.results || []
          this.hasMore = !!data.next
          
          if (this.page === 1) {
            this.transactions = list
          } else {
            this.transactions = [...this.transactions, ...list]
          }
        }
      } catch (e) {
        console.error('获取交易记录失败:', e)
        uni.showToast({
          title: '获取记录失败',
          icon: 'none'
        })
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.container {
  min-height: 100vh;
  background-color: #f5f5f5;
}

/* 筛选区域 */
.filter-section {
  background-color: #ffffff;
  padding: 20rpx 0;
  position: sticky;
  top: 0;
  z-index: 10;
}

.filter-scroll {
  white-space: nowrap;
}

.filter-list {
  display: inline-flex;
  padding: 0 20rpx;
  gap: 20rpx;
}

.filter-item {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 16rpx 32rpx;
  background-color: #f5f5f5;
  border-radius: 30rpx;
  font-size: 26rpx;
  color: #666666;
  transition: all 0.2s;
}

.filter-item.active {
  background-color: #007AFF;
  color: #ffffff;
}

/* 交易列表 */
.transaction-section {
  padding: 20rpx;
}

.transaction-item {
  display: flex;
  background-color: #ffffff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 16rpx;
}

.trans-icon {
  width: 80rpx;
  height: 80rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 20rpx;
  flex-shrink: 0;
}

.icon-text {
  font-size: 36rpx;
}

.trans-info {
  flex: 1;
  min-width: 0;
}

.trans-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10rpx;
}

.trans-type {
  font-size: 30rpx;
  font-weight: 500;
  color: #333333;
}

.trans-amount {
  font-size: 32rpx;
  font-weight: bold;
}

.amount-positive {
  color: #4caf50;
}

.amount-negative {
  color: #f44336;
}

.trans-detail {
  margin-bottom: 10rpx;
}

.trans-desc {
  font-size: 26rpx;
  color: #666666;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.trans-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.trans-time {
  font-size: 24rpx;
  color: #999999;
}

.trans-balance {
  font-size: 24rpx;
  color: #999999;
}

/* 加载更多 */
.load-more {
  padding: 30rpx;
  text-align: center;
}

.load-text {
  font-size: 26rpx;
  color: #999999;
}

/* 空状态 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 100rpx 0;
}

.empty-icon {
  font-size: 80rpx;
  margin-bottom: 20rpx;
}

.empty-text {
  font-size: 28rpx;
  color: #999999;
}
</style>
