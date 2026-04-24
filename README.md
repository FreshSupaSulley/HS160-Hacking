# Drone Hacking
I have a shitty Chinese(?) drone, the [HS160](https://www.holystone.com/en/Drones/Beginner/HS160). It's a foldable drone that you can fit in your palm and it's been collecting dust in my closet for years. I wanted to be able to control it from my laptop. I am not the first person to try to do this to a HolyStone product but it seems the protocol varies slightly between models, and I haven't found anyone reverse-engineering for the HS160. In this repo, I'm piggybacking on already reverse-engineered findings for different HolyStone models to help contribute to the generalized protocol that might exist underneath these drones.

The drone sets up an access point that the phone is supposed to join, then the shitty [HS-D2 app](https://play.google.com/store/apps/details?id=et.song.macrochip.wifi.app.hs&hl=en_US&pli=1) can communicate to the drone.

## The APK
Before jumping into hardware, I tried peeking into the Android APK to see if reverse-engineering would be easy... nope. No Java code to reverse engineer. It seems to load DLLs and communicate natively, and I don't know how to approach that so we're going to sniff the traffic instead.

## Wireshark
After gathering the AP specs necessary to capture the right channel / frequency (which in this case was *Channel 2 (2.4 GHz, 20 MHz)*), I began a WiFi network capture in monitor mode making sure to start it before I connected my phone to the drone's AP to capture the handshake. Because the WiFi network is password protected (WPA2), I had to decrypt the traffic in Wireshark by entering the [wpa-pwd](https://www.wireshark.org/docs/wsug_html_chunked/Ch80211Keys.html) *Decryption Key* (`6264657134:HolyStoneFPV-4032a0`), which allowed me to see the raw traffic. Luckily, there's no app-level encryption, so you can see the raw bytes (sometimes there's even (useless) clear text).

## Protocol
The drone's AP (as the router) is always *172.16.10.1*.

### TCP
The drone sends the video stream from :8888 to the app's inbound port :49778, where the response appears to be H264 data.

The app sends `00 01 02 03 04 05 06 07 08 09 25 25` from :49777 (:52885 in second capture) to the drone's :8888. The drone sends back a clear text response back of `noact\r\n`, so I assume this is control related. But the app also sends `00 01 02 03 04 05 06 07 08 09 28 28` (everything is the same except the last 2 bytes) from :49778 to also :8888. Notice how this is the same port as the video stream, so it could be related to that (quality control? A toggle?). I can't figure out what these are supposed to be.

### UDP
There seems to be some sort of "activation" protocol to first configure the drone. First, the client sends `0x42` to the drone. The drone seems to send back `UDP720P`. In the first packet capture file, this used the app's outbound port of 53368 (second capture file used :55254, so it probably doesn't matter) to the drone's 8080. Very interestingly, the second capture file also shows that this start byte was sent to 40.216.113.111, which is obviously not the router's IP.

Then the app sends `28 00`. Then the app and the drone synchronize when the app sends a command like this: `date -s "2025-12-13 15:10:36"`.

An 11 byte control packet is sent over to the drone on port 8080 many times per second. It always starts with **ff04**.

## Helpful resources
- [Capturing network traffic on an iPhone](https://www.thequantizer.com/tutorials/wireshark-iphone-traffic-capture/)
- https://youtu.be/1DPbO-RfyXc
- https://gobot.io/documentation/platforms/hs200/
- https://github.com/lancecaraccioli/holystone-hs110w
- https://github.com/tjhorner/dronelib
