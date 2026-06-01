package com.demo.webfluxside.adapter

import com.demo.webfluxside.port.RedisAttractionPort
import org.springframework.data.redis.core.StringRedisTemplate
import org.springframework.stereotype.Component

@Component
class RedisAdapter(
    private val redisTemplate: StringRedisTemplate
) : RedisAttractionPort {

    override fun getUser(userId: Long): String {

        return redisTemplate.opsForValue()
            .get("user:$userId")
            ?: "NOT_FOUND"

    }
}