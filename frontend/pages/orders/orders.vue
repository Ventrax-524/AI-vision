<template>
  <view class="container">
    <view class="tabs">
      <view class="tab" :class="{ active: role === 'published' }" @click="switchRole('published')">我发布的</view>
      <view class="tab" :class="{ active: role === 'accepted' }" @click="switchRole('accepted')">我接单的</view>
    </view>

    <scroll-view scroll-y class="order-list">
      <view class="order-card" v-for="item in items" :key="item.id">
        <!-- published view -->
        <template v-if="role === 'published'">
          <view class="order-header">
            <text class="order-title">{{ item.title }}</text>
            <text class="order-status">{{ taskStatusText(item.status) }}</text>
          </view>
          <view class="order-meta">
            <text>报酬 ¥{{ item.reward }} | 违约金 ¥{{ item.penalty }}</text>
          </view>
          <view class="actions" v-if="item.order">
            <button v-if="item.status === 1" class="action-btn primary" @click="contact(item.order.buyer_id)">联系TA</button>
            <button v-if="item.status === 3 && item.order && item.order.status === 2" class="action-btn primary" @click="confirmOrder(item.order.id)">确认完成</button>
            <button v-if="item.status === 3 && item.order && item.order.status === 2" class="action-btn danger" @click="dispute(item.order.id)">发起争议</button>
            <button v-if="item.status === 0" class="action-btn" @click="cancelTask(item.id)">取消任务</button>
          </view>
          <view class="actions" v-else-if="item.status === 0">
            <button class="action-btn" @click="cancelTask(item.id)">取消任务</button>
          </view>
        </template>

        <!-- accepted view -->
        <template v-else>
          <view class="order-header">
            <text class="order-title">{{ item.task?.title }}</text>
            <text class="order-status">{{ orderStatusText(item.status) }}</text>
          </view>
          <view class="order-meta">
            <text>报酬 ¥{{ item.task?.reward }} | 地址 {{ item.task?.address }}</text>
          </view>
          <view class="actions">
            <button v-if="item.status === 0" class="action-btn primary" @click="completeOrder(item.id)">标记完成</button>
            <button v-if="item.status === 0" class="action-btn" @click="cancelOrder(item.id)">取消</button>
          </view>
        </template>
      </view>
      <view class="empty" v-if="items.length === 0">
        <text>暂无订单</text>
      </view>
    </scroll-view>
  </view>
</template>

<script>
export default {
  data() {
    return {
      role: 'published',
      items: []
    }
  },
  onShow() {
    this.fetchOrders()
  },
  methods: {
    switchRole(role) {
      this.role = role
      this.fetchOrders()
    },
    async fetchOrders() {
      try {
        const res = await uni.$request({ url: `/orders/my?role=${this.role}` })
        this.items = res.data.items
      } catch (e) {
        console.error(e)
      }
    },
    taskStatusText(s) {
      const map = { 0: '待接单', 1: '已接单', 2: '执行中', 3: '待确认', 4: '已完成', 5: '已取消', 6: '争议中' }
      return map[s] || '未知'
    },
    orderStatusText(s) {
      const map = { 0: '待履约', 1: '履约中', 2: '待确认', 3: '已完成', 4: '已取消' }
      return map[s] || '未知'
    },
    async cancelTask(taskId) {
      // Simplified: find order by task and cancel
      uni.showToast({ title: '请通过订单取消', icon: 'none' })
    },
    async cancelOrder(orderId) {
      try {
        await uni.$request({ url: `/orders/cancel/${orderId}`, method: 'POST' })
        uni.showToast({ title: '已取消', icon: 'success' })
        this.fetchOrders()
      } catch (e) {}
    },
    async completeOrder(orderId) {
      try {
        await uni.$request({ url: `/orders/complete/${orderId}`, method: 'POST' })
        uni.showToast({ title: '已标记完成', icon: 'success' })
        this.fetchOrders()
      } catch (e) {}
    },
    async confirmOrder(orderId) {
      try {
        await uni.$request({ url: `/orders/confirm/${orderId}`, method: 'POST' })
        uni.showToast({ title: '已确认', icon: 'success' })
        this.fetchOrders()
      } catch (e) {}
    },
    contact(id) {
      uni.showToast({ title: '虚拟号码: 138****' + (id % 10000), icon: 'none' })
    },
    dispute(id) {
      uni.navigateTo({ url: `/pages/orders/dispute?id=${id}` })
    }
  }
}
</script>

<style scoped>
.container {
  padding-bottom: 20rpx;
}
.tabs {
  display: flex;
  background: #fff;
  border-bottom: 1rpx solid #eee;
}
.tab {
  flex: 1;
  text-align: center;
  padding: 24rpx 0;
  font-size: 30rpx;
  color: #666;
  position: relative;
}
.tab.active {
  color: #FF7E67;
  font-weight: 600;
}
.tab.active::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 30%;
  right: 30%;
  height: 4rpx;
  background: #FF7E67;
  border-radius: 2rpx;
}
.order-list {
  padding: 20rpx 30rpx;
  height: calc(100vh - 100rpx);
}
.order-card {
  background: #fff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
  box-shadow: 0 2rpx 12rpx rgba(0,0,0,0.04);
}
.order-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 16rpx;
}
.order-title {
  font-size: 30rpx;
  font-weight: 600;
  color: #333;
  flex: 1;
}
.order-status {
  font-size: 26rpx;
  color: #4A90E2;
}
.order-meta {
  font-size: 26rpx;
  color: #666;
  margin-bottom: 20rpx;
}
.actions {
  display: flex;
  gap: 16rpx;
}
.action-btn {
  flex: 1;
  font-size: 26rpx;
  padding: 14rpx 0;
  border-radius: 10rpx;
  background: #f2f2f2;
  color: #333;
}
.action-btn.primary {
  background: #FF7E67;
  color: #fff;
}
.action-btn.danger {
  background: #fff0f0;
  color: #d43c33;
}
.empty {
  text-align: center;
  padding: 60rpx;
  color: #999;
}
</style>
