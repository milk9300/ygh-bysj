<template>
  <div class="dashboard-container">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stat-cards">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background-color: #409EFF;">
            <i class="el-icon-user"></i>
          </div>
          <div class="stat-info">
            <p class="stat-value">{{ stats.user_stats.total || 0 }}</p>
            <p class="stat-label">用户总数</p>
            <p class="stat-sub">今日新增: {{ stats.user_stats.today_new || 0 }}</p>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background-color: #67C23A;">
            <i class="el-icon-s-order"></i>
          </div>
          <div class="stat-info">
            <p class="stat-value">{{ stats.order_stats.total || 0 }}</p>
            <p class="stat-label">订单总数</p>
            <p class="stat-sub">今日订单: {{ stats.order_stats.today_orders || 0 }}</p>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background-color: #E6A23C;">
            <i class="el-icon-s-custom"></i>
          </div>
          <div class="stat-info">
            <p class="stat-value">{{ stats.user_stats.runners || 0 }}</p>
            <p class="stat-label">跑腿员数</p>
            <p class="stat-sub">待审核: {{ stats.pending_applications || 0 }}</p>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background-color: #F56C6C;">
            <i class="el-icon-money"></i>
          </div>
          <div class="stat-info">
            <p class="stat-value">¥{{ stats.income_stats.total_income || '0.00' }}</p>
            <p class="stat-label">平台收入</p>
            <p class="stat-sub">今日: ¥{{ stats.income_stats.today_income || '0.00' }}</p>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 订单状态统计 -->
    <el-row :gutter="20" class="order-status-cards">
      <el-col :span="4">
        <el-card shadow="hover" class="status-card pending">
          <p class="status-value">{{ stats.order_stats.pending || 0 }}</p>
          <p class="status-label">待接单</p>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card shadow="hover" class="status-card in-progress">
          <p class="status-value">{{ stats.order_stats.in_progress || 0 }}</p>
          <p class="status-label">配送中</p>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card shadow="hover" class="status-card completed">
          <p class="status-value">{{ stats.order_stats.completed || 0 }}</p>
          <p class="status-label">已完成</p>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card shadow="hover" class="status-card cancelled">
          <p class="status-value">{{ stats.order_stats.cancelled || 0 }}</p>
          <p class="status-label">已取消</p>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card shadow="hover" class="status-card today-completed">
          <p class="status-value">{{ stats.order_stats.today_completed || 0 }}</p>
          <p class="status-label">今日完成</p>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card shadow="hover" class="status-card commission">
          <p class="status-value">¥{{ stats.income_stats.total_commission || '0.00' }}</p>
          <p class="status-label">佣金支出</p>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20" class="chart-row">
      <el-col :span="24">
        <el-card class="chart-card">
          <div slot="header" class="card-header">
            <span>订单趋势（近7天）</span>
            <el-radio-group v-model="chartType" size="small" @change="updateChart">
              <el-radio-button label="order">订单数</el-radio-button>
              <el-radio-button label="income">收入</el-radio-button>
            </el-radio-group>
          </div>
          <div ref="trendChart" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 最近订单 -->
    <el-card class="recent-orders">
      <div slot="header" class="card-header">
        <span>最近订单</span>
        <el-button type="text" @click="$router.push('/orders/list')">
          查看全部
        </el-button>
      </div>
      <el-table :data="recentOrders" style="width: 100%" v-loading="ordersLoading">
        <el-table-column prop="id" label="订单号" width="100" />
        <el-table-column prop="user_nickname" label="用户" width="120">
          <template slot-scope="scope">
            {{ scope.row.user_nickname || scope.row.user_phone || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="station_name" label="快递站" />
        <el-table-column prop="dormitory_name" label="宿舍楼" />
        <el-table-column prop="price" label="金额" width="100">
          <template slot-scope="scope">
            ¥{{ scope.row.price }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template slot-scope="scope">
            <el-tag :type="getStatusType(scope.row.status)" size="small">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template slot-scope="scope">
            {{ formatTime(scope.row.created_at) }}
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script>
import * as echarts from 'echarts'
import { getDashboardStats, getRecentOrders, getOrderTrend } from '@/api/dashboard'

export default {
  name: 'Dashboard',
  data() {
    return {
      stats: {
        user_stats: {
          total: 0,
          normal_users: 0,
          runners: 0,
          admins: 0,
          today_new: 0
        },
        order_stats: {
          total: 0,
          pending: 0,
          in_progress: 0,
          completed: 0,
          cancelled: 0,
          today_orders: 0,
          today_completed: 0
        },
        income_stats: {
          total_income: '0.00',
          today_income: '0.00',
          total_commission: '0.00'
        },
        pending_applications: 0
      },
      recentOrders: [],
      ordersLoading: false,
      chartType: 'order',
      trendData: {
        dates: [],
        order_counts: [],
        completed_counts: [],
        incomes: []
      },
      chart: null
    }
  },
  created() {
    this.fetchStats()
    this.fetchRecentOrders()
    this.fetchTrendData()
  },
  mounted() {
    // 监听窗口大小变化，重新调整图表
    window.addEventListener('resize', this.handleResize)
  },
  beforeDestroy() {
    window.removeEventListener('resize', this.handleResize)
    if (this.chart) {
      this.chart.dispose()
    }
  },
  methods: {
    async fetchStats() {
      try {
        const res = await getDashboardStats()
        if (res.code === 0) {
          this.stats = res.data
        }
      } catch (error) {
        console.error('获取统计数据失败:', error)
      }
    },
    async fetchRecentOrders() {
      this.ordersLoading = true
      try {
        const res = await getRecentOrders(10)
        if (res.code === 0) {
          this.recentOrders = res.data.results || res.data || []
        }
      } catch (error) {
        console.error('获取最近订单失败:', error)
      } finally {
        this.ordersLoading = false
      }
    },
    async fetchTrendData() {
      try {
        const res = await getOrderTrend(7)
        if (res.code === 0) {
          this.trendData = res.data
          this.$nextTick(() => {
            this.initChart()
          })
        }
      } catch (error) {
        console.error('获取趋势数据失败:', error)
        // 即使失败也初始化空图表
        this.$nextTick(() => {
          this.initChart()
        })
      }
    },
    initChart() {
      const chartDom = this.$refs.trendChart
      if (!chartDom) return
      
      if (this.chart) {
        this.chart.dispose()
      }
      
      this.chart = echarts.init(chartDom)
      this.updateChart()
    },
    updateChart() {
      if (!this.chart) {
        return
      }
      
      const isOrderChart = this.chartType === 'order'
      
      const option = {
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'shadow'
          }
        },
        legend: {
          data: isOrderChart ? ['新增订单', '完成订单'] : ['收入金额']
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: {
          type: 'category',
          data: this.trendData.dates
        },
        yAxis: {
          type: 'value',
          axisLabel: {
            formatter: isOrderChart ? '{value}' : '¥{value}'
          }
        },
        series: isOrderChart ? [
          {
            name: '新增订单',
            type: 'bar',
            data: this.trendData.order_counts,
            itemStyle: {
              color: '#409EFF'
            }
          },
          {
            name: '完成订单',
            type: 'bar',
            data: this.trendData.completed_counts,
            itemStyle: {
              color: '#67C23A'
            }
          }
        ] : [
          {
            name: '收入金额',
            type: 'line',
            data: this.trendData.incomes,
            smooth: true,
            areaStyle: {
              color: {
                type: 'linear',
                x: 0,
                y: 0,
                x2: 0,
                y2: 1,
                colorStops: [
                  { offset: 0, color: 'rgba(245, 108, 108, 0.3)' },
                  { offset: 1, color: 'rgba(245, 108, 108, 0.05)' }
                ]
              }
            },
            itemStyle: {
              color: '#F56C6C'
            }
          }
        ]
      }
      
      this.chart.setOption(option)
    },
    handleResize() {
      if (this.chart) {
        this.chart.resize()
      }
    },
    getStatusType(status) {
      const types = {
        0: 'info',
        1: 'warning',
        2: 'warning',
        3: 'success',
        4: 'success',
        5: 'danger',
        6: 'warning'
      }
      return types[status] || 'info'
    },
    getStatusText(status) {
      const texts = {
        0: '待接单',
        1: '已接单',
        2: '已取件',
        3: '已送达',
        4: '已完成',
        5: '已取消',
        6: '申请取消中'
      }
      return texts[status] || '未知'
    },
    formatTime(time) {
      if (!time) return '-'
      return time.replace('T', ' ').substring(0, 19)
    }
  }
}
</script>

<style lang="scss" scoped>
.dashboard-container {
  .stat-cards {
    margin-bottom: 20px;
  }
  
  .stat-card {
    ::v-deep .el-card__body {
      display: flex;
      align-items: center;
      padding: 20px;
    }
    
    .stat-icon {
      width: 60px;
      height: 60px;
      border-radius: 8px;
      display: flex;
      align-items: center;
      justify-content: center;
      margin-right: 16px;
      flex-shrink: 0;
      
      i {
        font-size: 28px;
        color: #fff;
      }
    }
    
    .stat-info {
      flex: 1;
      min-width: 0;
      
      .stat-value {
        font-size: 24px;
        font-weight: bold;
        color: #303133;
        margin-bottom: 4px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      
      .stat-label {
        font-size: 14px;
        color: #909399;
        margin-bottom: 4px;
      }
      
      .stat-sub {
        font-size: 12px;
        color: #C0C4CC;
      }
    }
  }
  
  .order-status-cards {
    margin-bottom: 20px;
    
    .status-card {
      text-align: center;
      
      ::v-deep .el-card__body {
        padding: 16px;
      }
      
      .status-value {
        font-size: 24px;
        font-weight: bold;
        margin-bottom: 8px;
      }
      
      .status-label {
        font-size: 14px;
        color: #909399;
      }
      
      &.pending .status-value {
        color: #909399;
      }
      
      &.in-progress .status-value {
        color: #E6A23C;
      }
      
      &.completed .status-value {
        color: #67C23A;
      }
      
      &.cancelled .status-value {
        color: #F56C6C;
      }
      
      &.today-completed .status-value {
        color: #409EFF;
      }
      
      &.commission .status-value {
        color: #E6A23C;
      }
    }
  }
  
  .chart-row {
    margin-bottom: 20px;
  }
  
  .chart-card {
    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    
    .chart-container {
      height: 300px;
    }
  }
  
  .recent-orders {
    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
  }
}
</style>
