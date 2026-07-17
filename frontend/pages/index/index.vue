<template>
  <view class="container">
    <!-- 定位栏 -->
    <view class="location-bar">
      <text class="location-icon">📍</text>
      <text class="location-text">{{ locationText }}</text>
    </view>

    <!-- 分类导航 -->
    <view class="category-nav">
      <view
        class="category-item"
        v-for="cat in categories"
        :key="cat"
        :class="{ active: currentCategory === cat }"
        @click="selectCategory(cat)"
      >
        <text>{{ cat }}</text>
      </view>
    </view>

    <!-- 任务瀑布流 -->
    <scroll-view scroll-y class="task-list" @scrolltolower="loadMore">
      <view class="task-card" v-for="task in tasks" :key="task.id" @click="goDetail(task.id)">
        <view class="task-header">
          <text class="task-title">{{ task.title }}</text>
          <text class="task-reward">¥{{ task.reward }}</text>
        </view>
        <view class="task-meta">
          <text class="meta-item">{{ task.category }}</text>
          <text class="meta-item" v-if="task.distance_text">{{ task.distance_text }}</text>
          <text class="meta-item">信用分:{{ task.seller_credit_score || 100 }}</text>
        </view>
        <view class="task-footer">
          <text class="time">{{ formatTime(task.created_at) }}</text>
          <text class="address" v-if="task.address">{{ task.address }}</text>
        </view>
      </view>
      <view class="empty" v-if="tasks.length === 0">
        <text>暂无任务，去发布一个吧</text>
      </view>
    </scroll-view>

    <!-- 发布按钮 -->
    <view class="fab" v-if="isCertified" @click="goPublish">
      <text class="fab-text">+ 发布需求</text>
    </view>
  </view>
</template>

<script>
export default {
  data() {
    return {
      locationText: '获取位置中...',
      lat: null,
      lng: null,
      categories: ['全部', '砍价', '陪同', '谈判', '排队', '其他'],
      currentCategory: '全部',
      tasks: [],
      page: 1,
      size: 10,
      isCertified: false
    }
  },
  onShow() {
    this.fetchTasks()
    this.checkCertified()
  },
  methods: {
    selectCategory(cat) {
      this.currentCategory = cat
      this.page = 1
      this.tasks = []
      this.fetchTasks()
    },
    async fetchTasks() {
      const category = this.currentCategory === '全部' ? '' : this.currentCategory
      try {
        const res = await uni.$request({
          url: `/tasks/list?page=${this.page}&size=${this.size}&category=${category}&lat=${this.lat || ''}&lng=${this.lng || ''}`
        })
        if (this.page === 1) {
          this.tasks = res.data.items
        } else {
          this.tasks = this.tasks.concat(res.data.items)
        }
      } catch (e) {
        console.error(e)
      }
    },
    loadMore() {
      this.page++
      this.fetchTasks()
    },
    goDetail(id) {
      uni.navigateTo({ url: `/pages/index/detail?id=${id}` })
    },
    goPublish() {
      uni.navigateTo({ url: '/pages/publish/publish' })
    },
    checkCertified() {
      const profile = uni.getStorageSync('profile')
      if (profile) {
        this.isCertified = profile.is_certified === 1
      }
    },
    formatTime(t) {
      if (!t) return ''
      const d = new Date(t)
      return `${d.getMonth() + 1}-${d.getDate()} ${d.getHours()}:${d.getMinutes()}`
    }
  }
}
</script>

<style scoped>
.container {
  padding-bottom: 120rpx;
}
.location-bar {
  display: flex;
  align-items: center;
  padding: 20rpx 30rpx;
  background: #fff;
}
.location-icon {
  margin-right: 10rpx;
}
.location-text {
  font-size: 28rpx;
  color: #333;
}
.category-nav {
  display: flex;
  padding: 20rpx 30rpx;
  background: #fff;
  border-bottom: 1rpx solid #eee;
  overflow-x: auto;
}
.category-item {
  padding: 12rpx 24rpx;
  margin-right: 16rpx;
  border-radius: 32rpx;
  background: #f2f2f2;
  font-size: 26rpx;
  color: #666;
  white-space: nowrap;
}
.category-item.active {
  background: #FF7E67;
  color: #fff;
}
.task-list {
  padding: 20rpx 30rpx;
  height: calc(100vh - 200rpx);
}
.task-card {
  background: #fff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
  box-shadow: 0 2rpx 12rpx rgba(0,0,0,0.04);
}
.task-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16rpx;
}
.task-title {
  font-size: 32rpx;
  font-weight: 600;
  color: #333;
  flex: 1;
}
.task-reward {
  font-size: 32rpx;
  color: #FF7E67;
  font-weight: 700;
}
.task-meta {
  display: flex;
  margin-bottom: 16rpx;
}
.meta-item {
  font-size: 24rpx;
  color: #4A90E2;
  background: rgba(74,144,226,0.08);
  padding: 6rpx 14rpx;
  border-radius: 8rpx;
  margin-right: 12rpx;
}
.task-footer {
  display: flex;
  justify-content: space-between;
  font-size: 24rpx;
  color: #999;
}
.empty {
  text-align: center;
  padding: 60rpx;
  color: #999;
  font-size: 28rpx;
}
.fab {
  position: fixed;
  right: 40rpx;
  bottom: 160rpx;
  background: #FF7E67;
  padding: 20rpx 36rpx;
  border-radius: 60rpx;
  box-shadow: 0 8rpx 24rpx rgba(255,126,103,0.4);
}
.fab-text {
  color: #fff;
  font-size: 28rpx;
  font-weight: 600;
}
</style>
