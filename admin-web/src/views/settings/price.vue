<template>
  <div class="price-settings-container">
    <!-- 定价说明 -->
    <el-card class="info-card">
      <div slot="header">
        <span>定价规则说明</span>
      </div>
      <el-alert
        title="当前定价规则"
        type="info"
        :closable="false"
        show-icon
      >
        <template slot="default">
          <ul class="price-info-list">
            <li><strong>小件包裹：</strong>固定 1 元</li>
            <li><strong>大件包裹：</strong>固定 2 元</li>
            <li><strong>紧急订单：</strong>用户自定义价格（3-50 元）</li>
          </ul>
        </template>
      </el-alert>
    </el-card>

    <!-- 佣金比例配置 -->
    <el-card class="config-card">
      <div slot="header">
        <span>佣金比例配置</span>
      </div>
      <div v-loading="loading" class="config-content">
        <el-form
          ref="priceForm"
          :model="priceForm"
          :rules="formRules"
          label-width="120px"
          style="max-width: 500px"
        >
          <el-form-item label="规则名称" prop="name">
            <el-input v-model="priceForm.name" placeholder="请输入规则名称" />
          </el-form-item>
          <el-form-item label="佣金比例" prop="commission_rate">
            <el-slider
              v-model="commissionPercent"
              :min="50"
              :max="100"
              :step="5"
              show-input
              :format-tooltip="formatTooltip"
            />
            <div class="commission-hint">
              跑腿员将获得订单金额的 <strong>{{ commissionPercent }}%</strong> 作为佣金
            </div>
          </el-form-item>
          <el-form-item label="状态" prop="is_active">
            <el-switch
              v-model="priceForm.is_active"
              active-text="启用"
              inactive-text="停用"
            />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="submitLoading" @click="handleSubmit">
              保存配置
            </el-button>
            <el-button @click="handleReset">
              重置
            </el-button>
          </el-form-item>
        </el-form>

        <!-- 佣金计算示例 -->
        <el-divider content-position="left">佣金计算示例</el-divider>
        <el-table :data="exampleData" style="max-width: 500px" border size="small">
          <el-table-column prop="type" label="包裹类型" width="100" />
          <el-table-column prop="price" label="订单金额" width="100" align="center" />
          <el-table-column prop="commission" label="跑腿员佣金" width="120" align="center">
            <template slot-scope="scope">
              <span class="text-success">{{ scope.row.commission }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="platform" label="平台收入" align="center">
            <template slot-scope="scope">
              <span class="text-primary">{{ scope.row.platform }}</span>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-card>

    <!-- 历史规则列表 -->
    <el-card class="history-card">
      <div slot="header">
        <span>历史规则记录</span>
      </div>
      <el-table
        v-loading="historyLoading"
        :data="ruleList"
        style="width: 100%"
        border
        size="small"
      >
        <el-table-column prop="id" label="ID" width="60" align="center" />
        <el-table-column prop="name" label="规则名称" min-width="150" />
        <el-table-column label="佣金比例" width="100" align="center">
          <template slot-scope="scope">
            {{ (scope.row.commission_rate * 100).toFixed(0) }}%
          </template>
        </el-table-column>
        <el-table-column label="状态" width="80" align="center">
          <template slot-scope="scope">
            <el-tag :type="scope.row.is_active ? 'success' : 'info'" size="mini">
              {{ scope.row.is_active ? '当前' : '历史' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" width="160" align="center">
          <template slot-scope="scope">
            {{ formatTime(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" align="center">
          <template slot-scope="scope">
            <el-button
              v-if="!scope.row.is_active"
              type="text"
              size="small"
              @click="handleActivate(scope.row)"
            >
              启用
            </el-button>
            <span v-else class="text-muted">当前规则</span>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script>
import { getPriceRules, createPriceRule, updatePriceRule } from '@/api/location'

export default {
  name: 'PriceSettings',
  data() {
    return {
      loading: false,
      historyLoading: false,
      submitLoading: false,
      ruleList: [],
      currentRule: null,
      priceForm: {
        id: null,
        name: '默认价格规则',
        commission_rate: 0.8,
        is_active: true
      },
      commissionPercent: 80,
      formRules: {
        name: [
          { required: true, message: '请输入规则名称', trigger: 'blur' }
        ]
      }
    }
  },
  computed: {
    exampleData() {
      const rate = this.commissionPercent / 100
      return [
        {
          type: '小件',
          price: '¥1.00',
          commission: `¥${(1 * rate).toFixed(2)}`,
          platform: `¥${(1 * (1 - rate)).toFixed(2)}`
        },
        {
          type: '大件',
          price: '¥2.00',
          commission: `¥${(2 * rate).toFixed(2)}`,
          platform: `¥${(2 * (1 - rate)).toFixed(2)}`
        },
        {
          type: '紧急订单',
          price: '¥10.00',
          commission: `¥${(10 * rate).toFixed(2)}`,
          platform: `¥${(10 * (1 - rate)).toFixed(2)}`
        }
      ]
    }
  },
  watch: {
    commissionPercent(val) {
      this.priceForm.commission_rate = val / 100
    }
  },
  created() {
    this.fetchPriceRules()
  },
  methods: {
    async fetchPriceRules() {
      this.loading = true
      this.historyLoading = true
      try {
        const res = await getPriceRules()
        if (res.code === 0) {
          this.ruleList = res.data || []
          // 找到当前激活的规则
          this.currentRule = this.ruleList.find(r => r.is_active)
          if (this.currentRule) {
            this.priceForm = {
              id: this.currentRule.id,
              name: this.currentRule.name,
              commission_rate: parseFloat(this.currentRule.commission_rate),
              is_active: this.currentRule.is_active
            }
            this.commissionPercent = Math.round(this.priceForm.commission_rate * 100)
          }
        } else {
          this.$message.error(res.message || '获取价格规则失败')
        }
      } catch (error) {
        console.error('获取价格规则失败:', error)
        this.$message.error('获取价格规则失败')
      } finally {
        this.loading = false
        this.historyLoading = false
      }
    },
    formatTooltip(val) {
      return `${val}%`
    },
    handleReset() {
      if (this.currentRule) {
        this.priceForm = {
          id: this.currentRule.id,
          name: this.currentRule.name,
          commission_rate: parseFloat(this.currentRule.commission_rate),
          is_active: this.currentRule.is_active
        }
        this.commissionPercent = Math.round(this.priceForm.commission_rate * 100)
      } else {
        this.priceForm = {
          id: null,
          name: '默认价格规则',
          commission_rate: 0.8,
          is_active: true
        }
        this.commissionPercent = 80
      }
    },
    async handleSubmit() {
      try {
        await this.$refs.priceForm.validate()
      } catch (e) {
        return
      }

      this.submitLoading = true
      try {
        const data = {
          name: this.priceForm.name,
          commission_rate: this.priceForm.commission_rate,
          is_active: this.priceForm.is_active
        }

        let res
        if (this.priceForm.id) {
          // 更新已有规则
          res = await updatePriceRule(this.priceForm.id, data)
        } else {
          // 创建新规则
          res = await createPriceRule(data)
        }
        
        if (res.code === 0) {
          this.$message.success('配置保存成功')
          this.fetchPriceRules()
        } else {
          this.$message.error(res.message || '保存失败')
        }
      } catch (error) {
        console.error('保存失败:', error)
        this.$message.error('保存失败')
      } finally {
        this.submitLoading = false
      }
    },
    async handleActivate(row) {
      try {
        await this.$confirm('确定要启用该规则吗？启用后将替换当前规则。', '提示', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })

        const res = await updatePriceRule(row.id, {
          name: row.name,
          commission_rate: row.commission_rate,
          is_active: true
        })

        if (res.code === 0) {
          this.$message.success('规则已启用')
          this.fetchPriceRules()
        } else {
          this.$message.error(res.message || '启用失败')
        }
      } catch (e) {
        if (e !== 'cancel') {
          console.error('启用失败:', e)
        }
      }
    },
    formatTime(time) {
      if (!time) return '-'
      return time.replace('T', ' ').substring(0, 19)
    }
  }
}
</script>

<style lang="scss" scoped>
.price-settings-container {
  .info-card {
    margin-bottom: 20px;

    .price-info-list {
      margin: 0;
      padding-left: 20px;
      line-height: 1.8;

      li {
        margin-bottom: 4px;
      }
    }
  }

  .config-card {
    margin-bottom: 20px;

    .config-content {
      .commission-hint {
        margin-top: 8px;
        font-size: 13px;
        color: #909399;
      }
    }

    .text-success {
      color: #67C23A;
      font-weight: 500;
    }

    .text-primary {
      color: #409EFF;
      font-weight: 500;
    }
  }

  .history-card {
    .text-muted {
      color: #C0C4CC;
      font-size: 12px;
    }
  }
}
</style>
