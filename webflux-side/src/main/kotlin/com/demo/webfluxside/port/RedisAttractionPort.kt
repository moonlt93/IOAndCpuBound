package com.demo.webfluxside.port

interface RedisAttractionPort {
    fun getUser(userId: Long): String
}
