<template>
  <div class="order-list-container">
    <!-- 搜索筛选区域 -->
    <el-card class="filter-card">
      <el-form :inline="true" :model="queryParams" class="filter-form">
        <el-form-item label="搜索">
          <el-input
            v-model="queryParams.search"
            placeholder="订单ID/取件码/收件人"
            clearable
            style="width: 180px"
            @keyup.enter.native="handleSearch"
          />
        </el-form-item>
        <el-form-item label="订单状态">
          <el-select
            v-model="queryParams.status"
            placeholder="全部状态"
            clearable
            style="width: 140px"
          >
            <el-option
              v-for="item in statusOptions"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="创建时间">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="yyyy-MM-dd"
            style="width: 260px"
            @change="handleDateChange"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" icon="el-icon-search" @click="handleSearch">
            搜索
          </el-button>
          <el-button icon="el-icon-refresh" @click="handleReset">
            重置
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 订单表格 -->
    <el-card class="table-card">
      <el-table
        v-loading="loading"
        :data="orderList"
        style="width: 100%"
        border
      >
        <el-table-column prop="id" label="订单ID" width="80" align="center" />
        <el-table-column label="发单用户" min-width="140">
          <template slot-scope="scope">
            <div class="user-info-cell">
              <p class="nickname">{{ scope.row.user_nickname || '未知用户' }}</p>
              <p class="phone">{{ scope.row.user_phone || '-' }}</p>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="快递站" width="120" align="center">
          <template slot-scope="scope">
            {{ scope.row.station_name || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="配送宿舍" width="120" align="center">
          <template slot-scope="scope">
            {{ scope.row.dormitory_name || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="取件码" width="100" align="center">
          <template slot-scope="scope">
            <span class="pickup-code">{{ scope.row.pickup_code }}</span>
          </template>
        </el-table-column>
        <el-table-column label="收件人" width="90" align="center">
          <template slot-scope="scope">
            {{ scope.row.receiver_name }}
          </template>
        </el-table-column>
        <el-table-column label="包裹类型" width="90" align="center">
          <template slot-scope="scope">
            <el-tag :type="getPackageTypeTag(scope.row.package_type)" size="small">
              {{ scope.row.package_type_display }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="金额" width="80" align="center">
          <template slot-scope="scope">
            <span class="price">¥{{ scope.row.price }}</span>
          </template>
        </el-table-column>
        <el-table-column label="佣金" width="80" align="center">
          <template slot-scope="scope">
            <span class="commission">¥{{ scope.row.commission }}</span>
          </template>
        </el-table-column>
        <el-table-column label="跑腿员" width="120">
          <template slot-scope="scope">
            <div v-if="scope.row.runner_nickname" class="user-info-cell">
              <p class="nickname">{{ scope.row.runner_nickname }}</p>
              <p class="phone">{{ scope.row.runner_phone || '-' }}</p>
            </div>
            <span v-else class="text-muted">未接单</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template slot-scope="scope">
            <el-tag :type="getStatusType(scope.row.status)" size="small">
              {{ scope.row.status_display }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" width="160" align="center">
          <template slot-scope="scope">
            {{ formatTime(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" align="center" fixed="right">
          <template slot-scope="scope">
            <el-button
              type="text"
              size="small"
              @click="handleViewDetail(scope.row)"
            >
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          background
          layout="total, sizes, prev, pager, next, jumper"
          :total="total"
          :page-size="queryParams.page_size"
          :page-sizes="[10, 20, 50, 100]"
          :current-page="queryParams.page"
          @size-change="handleSizeChange"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>

    <!-- 订单详情弹窗 -->
    <el-dialog
      title="订单详情"
      :visible.sync="detailDialogVisible"
      width="700px"
      :close-on-click-modal="false"
    >
      <div v-if="currentOrder" class="order-detail-dialog">
        <!-- 基本信息 -->
        <el-descriptions title="基本信息" :column="2" border>
          <el-descriptions-item label="订单ID">{{ currentOrder.id }}</el-descriptions-item>
          <el-descriptions-item label="订单状态">
            <el-tag :type="getStatusType(currentOrder.status)" size="small">
              {{ currentOrder.status_display }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="包裹类型">
            <el-tag :type="getPackageTypeTag(currentOrder.package_type)" size="small">
              {{ currentOrder.package_type_display }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="订单金额">
            <span class="price">¥{{ currentOrder.price }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="跑腿员佣金">
            <span class="commission">¥{{ currentOrder.commission }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="取件码">
            <span class="pickup-code">{{ currentOrder.pickup_code }}</span>
          </el-descriptions-item>
        </el-descriptions>

        <!-- 地点信息 -->
        <el-descriptions title="地点信息" :column="2" border style="margin-top: 20px">
          <el-descriptions-item label="快递站">
            {{ currentOrder.station ? currentOrder.station.name : '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="站点地址">
            {{ currentOrder.station ? currentOrder.station.address : '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="配送宿舍">
            {{ currentOrder.dormitory ? currentOrder.dormitory.name : '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="宿舍区域">
            {{ currentOrder.dormitory ? currentOrder.dormitory.area : '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="收件人">{{ currentOrder.receiver_name }}</el-descriptions-item>
          <el-descriptions-item label="详细地址">{{ currentOrder.address_detail }}</el-descriptions-item>
          <el-descriptions-item label="备注" :span="2">{{ currentOrder.remark || '无' }}</el-descriptions-item>
        </el-descriptions>

        <!-- 用户信息 -->
        <el-descriptions title="用户信息" :column="2" border style="margin-top: 20px">
          <el-descriptions-item label="发单用户">
            {{ currentOrder.user ? (currentOrder.user.nickname || '未知用户') : '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="用户手机">
            {{ currentOrder.user ? (currentOrder.user.phone || '-') : '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="跑腿员">
            {{ currentOrder.runner ? (currentOrder.runner.nickname || '未知跑腿员') : '未接单' }}
          </el-descriptions-item>
          <el-descriptions-item label="跑腿员手机">
            {{ currentOrder.runner ? (currentOrder.runner.phone || '-') : '-' }}
          </el-descriptions-item>
        </el-descriptions>

        <!-- 状态流程时间线 -->
        <div class="timeline-section">
          <h4>状态流程</h4>
          <el-timeline>
            <el-timeline-item
              v-for="(item, index) in orderTimeline"
              :key="index"
              :timestamp="item.time"
              :type="item.type"
              :color="item.color"
              placement="top"
            >
              {{ item.content }}
            </el-timeline-item>
          </el-timeline>
        </div>
      </div>
      <span slot="footer" class="dialog-footer">
        <el-button @click="detailDialogVisible = false">关闭</el-button>
      </span>
    </el-dialog>
  </div>
</template>


<script>
import { getOrderList, getOrderDetail } from '@/api/order'

export default {
  name: 'OrderList',
  data() {
    return {
      loading: false,
      orderList: [],
      total: 0,
      queryParams: {
        search: '',
        status: '',
        start_date: '',
        end_date: '',
        page: 1,
        page_size: 10
      },
      dateRange: [],
      statusOptions: [
        { value: 0, label: '待接单' },
        { value: 1, label: '已接单' },
        { value: 2, label: '已取件' },
        { value: 3, label: '已送达' },
        { value: 4, label: '已完成' },
        { value: 5, label: '已取消' },
        { value: 6, label: '申请取消中' }
      ],
      detailDialogVisible: false,
      currentOrder: null
    }
  },
  computed: {
    orderTimeline() {
      if (!this.currentOrder) return []
      
      const timeline = []
      const order = this.currentOrder
      
      // 创建订单
      if (order.created_at) {
        timeline.push({
          content: '订单创建',
          time: this.formatTime(order.created_at),
          type: 'primary',
          color: '#409EFF'
        })
      }
      
      // 接单
      if (order.accepted_at) {
        timeline.push({
          content: '跑腿员接单',
          time: this.formatTime(order.accepted_at),
          type: 'success',
          color: '#67C23A'
        })
      }
      
      // 取件
      if (order.picked_at) {
        timeline.push({
          content: '已取件',
          time: this.formatTime(order.picked_at),
          type: 'success',
          color: '#67C23A'
        })
      }
      
      // 送达
      if (order.delivered_at) {
        timeline.push({
          content: '已送达',
          time: this.formatTime(order.delivered_at),
          type: 'success',
          color: '#67C23A'
        })
      }
      
      // 完成
      if (order.completed_at) {
        timeline.push({
          content: '订单完成',
          time: this.formatTime(order.completed_at),
          type: 'success',
          color: '#67C23A'
        })
      }
      
      // 取消
      if (order.cancelled_at) {
        timeline.push({
          content: '订单取消',
          time: this.formatTime(order.cancelled_at),
          type: 'danger',
          color: '#F56C6C'
        })
      }
      
      return timeline
    }
  },
  created() {
    this.fetchOrderList()
  },
  methods: {
    async fetchOrderList() {
      this.loading = true
      try {
        const params = { ...this.queryParams }
        // 移除空值参数
        Object.keys(params).forEach(key => {
          if (params[key] === '' || params[key] === null || params[key] === undefined) {
            delete params[key]
          }
        })
        
        const res = await getOrderList(params)
        if (res.code === 0) {
          this.orderList = res.data.results || []
          this.total = res.data.count || 0
        } else {
          this.$message.error(res.message || '获取订单列表失败')
        }
      } catch (error) {
        console.error('获取订单列表失败:', error)
        this.$message.error('获取订单列表失败')
      } finally {
        this.loading = false
      }
    },
    handleSearch() {
      this.queryParams.page = 1
      this.fetchOrderList()
    },
    handleReset() {
      this.queryParams = {
        search: '',
        status: '',
        start_date: '',
        end_date: '',
        page: 1,
        page_size: 10
      }
      this.dateRange = []
      this.fetchOrderList()
    },
    handleDateChange(val) {
      if (val && val.length === 2) {
        this.queryParams.start_date = val[0]
        this.queryParams.end_date = val[1]
      } else {
        this.queryParams.start_date = ''
        this.queryParams.end_date = ''
      }
    },
    handleSizeChange(size) {
      this.queryParams.page_size = size
      this.queryParams.page = 1
      this.fetchOrderList()
    },
    handlePageChange(page) {
      this.queryParams.page = page
      this.fetchOrderList()
    },
    async handleViewDetail(row) {
      try {
        const res = await getOrderDetail(row.id)
        if (res.code === 0) {
          this.currentOrder = res.data
          this.detailDialogVisible = true
        } else {
          this.$message.error(res.message || '获取订单详情失败')
        }
      } catch (error) {
        console.error('获取订单详情失败:', error)
        this.$message.error('获取订单详情失败')
      }
    },
    getStatusType(status) {
      const types = {
        0: 'info',      // 待接单
        1: 'primary',   // 已接单
        2: 'warning',   // 已取件
        3: '',          // 已送达
        4: 'success',   // 已完成
        5: 'danger',    // 已取消
        6: 'warning'    // 申请取消中
      }
      return types[status] || 'info'
    },
    getPackageTypeTag(type) {
      const types = {
        'small': 'info',
        'large': 'warning',
        'urgent': 'danger'
      }
      return types[type] || 'info'
    },
    formatTime(time) {
      if (!time) return '-'
      return time.replace('T', ' ').substring(0, 19)
    }
  }
}
</script>

<style lang="scss" scoped>
.order-list-container {
  .filter-card {
    margin-bottom: 20px;
    
    .filter-form {
      margin-bottom: -18px;
    }
  }
  
  .table-card {
    .user-info-cell {
      .nickname {
        font-weight: 500;
        color: #303133;
        margin-bottom: 2px;
      }
      
      .phone {
        font-size: 12px;
        color: #909399;
      }
    }
    
    .pickup-code {
      font-family: monospace;
      font-weight: 600;
      color: #409EFF;
    }
    
    .price {
      color: #E6A23C;
      font-weight: 500;
    }
    
    .commission {
      color: #67C23A;
      font-weight: 500;
    }
    
    .text-muted {
      color: #C0C4CC;
    }
    
    .pagination-wrapper {
      margin-top: 20px;
      display: flex;
      justify-content: flex-end;
    }
  }
  
  .order-detail-dialog {
    .price {
      color: #E6A23C;
      font-weight: 600;
      font-size: 16px;
    }
    
    .commission {
      color: #67C23A;
      font-weight: 600;
      font-size: 16px;
    }
    
    .pickup-code {
      font-family: monospace;
      font-weight: 600;
      color: #409EFF;
      font-size: 16px;
    }
    
    .timeline-section {
      margin-top: 20px;
      
      h4 {
        margin-bottom: 15px;
        color: #303133;
        font-size: 14px;
        font-weight: 600;
      }
    }
    
    ::v-deep .el-descriptions__title {
      font-size: 14px;
      font-weight: 600;
    }
    
    ::v-deep .el-descriptions-item__label {
      width: 100px;
      font-weight: 500;
    }
  }
}
</style>
