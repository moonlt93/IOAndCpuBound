package com.demo.webfluxside.domain.event

data class StreamEvent(

    val step: String,
    val message: String,
    val value: Any? = null

)
