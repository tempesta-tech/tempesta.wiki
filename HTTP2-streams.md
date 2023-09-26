First of all we explored how the different browsers create streams.
* As can be seen below Chromium and Opera browsers use exclusive flag for every new created stream. So stream priority tree is a list of streams for this browser and the weight of streams doesn't have matter.
* Firefox build complex priority tree, without exclusive flag and use weights to prioritize streams. CSS and JavaScript code have greater priority than pictures.
* Quite often we send responses out of priority, since responses for lower priority streams arrive earlier from the back-end server.
* Chromium and Opera use priority frames to change stream dependency on fly.

Secondly we choose data structure to implement stream priority queue. We use [WFQ](https://www.mew.org/~kazu/material/2015-http2-priority2.pdf) because fairness is proved already for this queue. There are a lot of data structures which can be used to implement WFQ (list, different types of heaps and different types of trees). We use google benchmark to compare them. As can be seen below [ebtree](http://wtarreau.blogspot.com/2011/12/elastic-binary-trees-ebtree.html) is the best choice (for example nginx uses linked list, which is much worse):
------------------------------------------------------------------
Benchmark                        Time             CPU   Iterations
------------------------------------------------------------------
BM_ebtree_insert_delete       51.1 ns         51.1 ns     13222080
BM_fheap_insert_delete         148 ns          148 ns      3486749

We send resources with the same priority one by one (except JPEG images), because they have benefit from sequentially sending.

## Chromium (Chromium 116.0.5845.187)
* Create new stream (id 1 weight 256 exclusive 1 depends from stream with id 0 connection ffff8be8e3869538) (The HTML file for the page itself, h_len 244 b_len 25865)
* finished to send data for stream with id 1
* Create new stream (id 3 weight 256 exclusive 1 depends from stream with id 0 connection ffff8be8e3869538) (css, h_len 79 b_len 2436)
* Create new stream (id 5 weight 256 exclusive 1 depends from stream with id 3 connection ffff8be8e3869538) (css, h_len 33 b_len 8550)
* finished to send data for stream with id 5
* finished to send data for stream with id 3
* Create new stream (id 7 weight 183 exclusive 1 depends from stream with id 0 connection ffff8be8e3869538) (javascript code, h_len 41 b_len 21634)
* Create new stream (id 9 weight 183 exclusive 1 depends from stream with id 7 connection ffff8be8e3869538) (css, h_len 56 b_len 4354)
* Create new stream (id 11 weight 147 exclusive 1 depends from stream with id 9 connection ffff8be8e3869538) (picture *.png format, h_len 41 b_len 6040)
* Create new stream (id 13 weight 147 exclusive 1 depends from stream with id 11 connection ffff8be8e3869538) (picture *.png format, h_len 234 b_len 31288)
* Create new stream (id 15 weight 147 exclusive 1 depends from stream with id 13 connection ffff8be8e3869538) (picture *.png format, h_len 70 b_len 3547)
* Create new stream (id 17 weight 147 exclusive 1 depends from stream with id 15 connection ffff8be8e3869538) (picture *.png format, h_len 32 b_len 2505)
* Create new stream (id 19 weight 147 exclusive 1 depends from stream with id 17 connection ffff8be8e3869538) (picture *.png format, h_len 62 b_len 1776)
* Create new stream (id 21 weight 147 exclusive 1 depends from stream with id 19 connection ffff8be8e3869538) (picture *.png format, h_len 70 b_len 2023)
* Create new stream (id 23 weight 147 exclusive 1 depends from stream with id 21 connection ffff8be8e3869538) (picture *.png format, h_len 32 b_len 2892)
* Create new stream (id 25 weight 147 exclusive 1 depends from stream with id 23 connection ffff8be8e3869538) (picture *.png format, h_len 33 b_len 4451)
* Create new stream (id 27 weight 147 exclusive 1 depends from stream with id 25 connection ffff8be8e3869538) (picture *.png format, h_len 70 b_len 3469)
* Create new stream (id 29 weight 147 exclusive 1 depends from stream with id 27 connection ffff8be8e3869538) (picture *.png format, h_len 37 b_len 14710)
* Create new stream (id 31 weight 147 exclusive 1 depends from stream with id 29 connection ffff8be8e3869538) (picture *.png format, h_len 70 b_len 3962)
* Create new stream (id 33 weight 147 exclusive 1 depends from stream with id 31 connection ffff8be8e3869538) (picture *.png format, h_len 33 b_len 2682)
* Create new stream (id 35 weight 147 exclusive 1 depends from stream with id 33 connection ffff8be8e3869538) (picture *.png format, h_len 37 b_len 12739)
* Create new stream (id 37 weight 147 exclusive 1 depends from stream with id 35 connection ffff8be8e3869538) (picture *.png format, h_len 33 b_len 4462)
* Create new stream (id 39 weight 147 exclusive 1 depends from stream with id 37 connection ffff8be8e3869538) (picture *.png format, h_len 33 b_len 7344)
* Create new stream (id 41 weight 147 exclusive 1 depends from stream with id 39 connection ffff8be8e3869538) (picture *.svg format, h_len 46 b_len 3861)
* Create new stream (id 43 weight 147 exclusive 1 depends from stream with id 41 connection ffff8be8e3869538) (picture *.svg format, h_len 32 b_len 1057)
* Create new stream (id 45 weight 147 exclusive 1 depends from stream with id 43 connection ffff8be8e3869538) (picture *.svg format, h_len 70 b_len 1087)
* Create new stream (id 47 weight 147 exclusive 1 depends from stream with id 45 connection ffff8be8e3869538) (picture *.svg format, h_len 32 b_len 2865)
* Create new stream (id 49 weight 147 exclusive 1 depends from stream with id 47 connection ffff8be8e3869538) (picture *.svg format, h_len 32 b_len 2143)
* Create new stream (id 51 weight 147 exclusive 1 depends from stream with id 49 connection ffff8be8e3869538) (picture *.png format, h_len 84 b_len 376863)
* Create new stream (id 53 weight 147 exclusive 1 depends from stream with id 51 connection ffff8be8e3869538) (picture *.JFIF format, h_len 78 b_len 30950)
* Create new stream (id 55 weight 147 exclusive 1 depends from stream with id 53 connection ffff8be8e3869538) (picture *.png format, h_len 35 b_len 4604)
* Create new stream (id 57 weight 147 exclusive 1 depends from stream with id 55 connection ffff8be8e3869538) (picture *.JFIF format, h_len 49 b_len 11986)
* Create new stream (id 59 weight 147 exclusive 1 depends from stream with id 57 connection ffff8be8e3869538) (picture *.png format, h_len 32 b_len 1574)
* finished to send data for stream with id 15
* finished to send data for stream with id 21
* finished to send data for stream with id 19
* finished to send data for stream with id 23
* finished to send data for stream with id 11
* finished to send data for stream with id 9
* finished to send data for stream with id 17
* finished to send data for stream with id 25
* finished to send data for stream with id 27
* finished to send data for stream with id 31
* finished to send data for stream with id 37
* finished to send data for stream with id 39
* finished to send data for stream with id 41
* finished to send data for stream with id 43
* finished to send data for stream with id 45
* finished to send data for stream with id 47
* finished to send data for stream with id 49
* finished to send data for stream with id 59
* finished to send data for stream with id 55
* finished to send data for stream with id 57
* finished to send data for stream with id 53
* finished to send data for stream with id 7
* finished to send data for stream with id 13
* finished to send data for stream with id 29
* finished to send data for stream with id 33
* finished to send data for stream with id 35
* finished to send data for stream with id 51
* Create new stream (id 61 weight 220 exclusive 1 depends from stream with id 0 connection ffff8be8e3869538) (javascript code, h_len 46 b_len 191669)
* Create new stream (id 63 weight 147 exclusive 1 depends from stream with id 61 connection ffff8be8e3869538 (picture *.png format, h_len 72 b_len 24475)
* finished to send data for stream with id 61
* finished to send data for stream with id 63
* Create new stream (id 65 weight 147 exclusive 1 depends from stream with id 0 connection ffff8be8e3869538) (picture *.png format, h_len 40 b_len 2683)
* Create new stream (id 67 weight 220 exclusive 1 depends from stream with id 65 connection ffff8be8e3869538) (picture *.png format, h_len 69 b_len 384)
* finished to send data for stream with id 67
* finished to send data for stream with id 65

## Firefox (Mozilla Firefox 117.0)
* Create new stream (id 3 weight 0 exclusive 0 depends from stream with id 0 connection ffff893da78054e0)
* Create new stream (id 5 weight 0 exclusive 0 depends from stream with id 0 connection ffff893da78054e0)
* Create new stream (id 7 weight 0 exclusive 0 depends from stream with id 0 connection ffff893da78054e0)
* Create new stream (id 9 weight 0 exclusive 0 depends from stream with id 0 connection ffff893da78054e0)
* Create new stream (id 11 weight 0 exclusive 0 depends from stream with id 0 connection ffff893da78054e0)
* Create new stream (id 13 weight 0 exclusive 0 depends from stream with id 0 connection ffff893da78054e0)
* Create new stream (id 15 weight 42 exclusive 0 depends from stream with id 13 connection ffff893da78054e0) (The HTML file for the page itself, h_len 244 b_len 25865)
* finished to send data for stream with id 15
* Create new stream (id 17 weight 42 exclusive 0 depends from stream with id 3 connection ffff893da78054e0) (css, h_len 33 b_len 8550)
* Create new stream (id 19 weight 22 exclusive 0 depends from stream with id 3 connection ffff893da78054e0) (css, h_len 79 b_len 2436)
* Create new stream (id 21 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format, h_len 33 b_len 6040)
* Create new stream (id 23 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format, h_len 75 b_len 31288)
* Create new stream (id 25 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format, h_len 70 b_len 3547)
* Create new stream (id 27 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format, h_len 32 b_len 2505)
* Create new stream (id 29 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format, h_len 70 b_len 1776)
* Create new stream (id 31 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format, h_len 80 b_len 2023)
* Create new stream (id 33 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format, h_len 32 b_len 2892)
* Create new stream (id 35 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format, h_len 40 b_len 4451)
* Create new stream (id 37 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format, h_len 70 b_len 3469)
* Create new stream (id 39 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format, h_len 40 b_len 14710)
* Create new stream (id 41 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format, h_len 70 b_len 3962)
* Create new stream (id 43 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format, h_len 32 b_len 2682)
* Create new stream (id 45 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format, h_len 39 b_len 12739)
* Create new stream (id 47 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format, h_len 33 b_len 4462)
* Create new stream (id 49 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format, h_len 33 b_len 7344)
* Create new stream (id 51 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.svg format, h_len 32 b_len 3861)
* Create new stream (id 53 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.svg format, h_len 46 b_len 1057)
* Create new stream (id 55 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.svg format, h_len 32 b_len 1087)
* Create new stream (id 57 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.svg format, h_len 32 b_len 2865)
* Create new stream (id 59 weight 12 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.svg format, h_len 70 b_len 2143)
* Create new stream (id 61 weight 22 exclusive 0 depends from stream with id 5 connection ffff893da78054e0) (javascript code, h_len 34 b_len 21634)
* Create new stream (id 63 weight 22 exclusive 0 depends from stream with id 5 connection ffff893da78054e0) (css, h_len 56 b_len 4354)
* finished to send data for stream with id 31
* finished to send data for stream with id 29
* finished to send data for stream with id 25
* finished to send data for stream with id 53
* finished to send data for stream with id 59
* finished to send data for stream with id 55
* finished to send data for stream with id 37
* finished to send data for stream with id 43
* finished to send data for stream with id 33
* finished to send data for stream with id 19
* finished to send data for stream with id 17
* finished to send data for stream with id 63
* finished to send data for stream with id 57
* finished to send data for stream with id 27
* finished to send data for stream with id 47
* finished to send data for stream with id 41
* finished to send data for stream with id 51
* finished to send data for stream with id 21
* finished to send data for stream with id 61
* finished to send data for stream with id 45
* finished to send data for stream with id 39
* finished to send data for stream with id 35
* finished to send data for stream with id 49
* finished to send data for stream with id 23
* Create new stream (id 65 weight 13 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format, h_len 84 b_len 376863)
* Create new stream (id 67 weight 13 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.JFIF format, h_len 72 b_len 30950)
* Create new stream (id 69 weight 13 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format, h_len 196 b_len 4604)
* Create new stream (id 71 weight 13 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.JFIF format, h_len 45 b_len 11986)
* Create new stream (id 73 weight 13 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format, h_len 47 b_len 1574)
* finished to send data for stream with id 73
* Create new stream (id 75 weight 22 exclusive 0 depends from stream with id 5 connection ffff893da77f3fa8) (javascript code, h_len 74 b_len 191669)
* finished to send data for stream with id 69
* finished to send data for stream with id 71
* finished to send data for stream with id 67
* finished to send data for stream with id 75
* Create new stream (id 77 weight 23 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format,  h_len 70 b_len 2683)
* Create new stream (id 79 weight 23 exclusive 0 depends from stream with id 11 connection ffff893da78054e0) (picture *.png format,  h_len 12 b_len 2683)
* finished to send data for stream with id 65
* finished to send data for stream with id 77
* finished to send data for stream with id 79
* Create new stream (id 81 weight 13 exclusive 0 depends from stream with id 11 connection ffff893da77f3fa8) (picture *.png format,  h_len 69 b_len 384)
* finished to send data for stream with id 81

## Opera (102.0.4880.56)
* Create new stream (id 1 weight 256 exclusive 1 depends from stream with id 0 connection ffff8be8eb760000) (The HTML file for the page itself, h_len 244 b_len 25865)
* finished to send data for stream with id 1
* Create new stream (id 3 weight 256 exclusive 1 depends from stream with id 0 connection ffff8be8eb760000) (css, h_len 33 b_len 8550)
* Create new stream (id 5 weight 256 exclusive 1 depends from stream with id 3 connection ffff8be8eb760000) (css, h_len 79 b_len 2436)
* finished to send data for stream with id 5
* finished to send data for stream with id 3
* Create new stream (id 7 weight 183 exclusive 1 depends from stream with id 0 connection ffff8be8eb760000) (picture *.JFIF format, h_len 40 b_len 11986)
* Create new stream (id 9 weight 183 exclusive 1 depends from stream with id 7 connection ffff8be8eb760000) (css, h_len 56 b_len 4354)
* Create new stream (id 11 weight 147 exclusive 1 depends from stream with id 9 connection ffff8be8eb760000) (picture *.png format, h_len 41 b_len 6040)
* Create new stream (id 13 weight 147 exclusive 1 depends from stream with id 11 connection ffff8be8eb760000) (picture *.png format, h_len 78 b_len 31288)
* Create new stream (id 15 weight 147 exclusive 1 depends from stream with id 13 connection ffff8be8eb760000) (picture *.png format, h_len 70 b_len 3547)
* Create new stream (id 17 weight 147 exclusive 1 depends from stream with id 15 connection ffff8be8eb760000) (picture *.png format, h_len 62 b_len 2505)
* Create new stream (id 19 weight 147 exclusive 1 depends from stream with id 17 connection ffff8be8eb760000) (picture *.png format, h_len 32 b_len 1776)
* Create new stream (id 21 weight 147 exclusive 1 depends from stream with id 19 connection ffff8be8eb760000) (picture *.png format, h_len 80 b_len 2023)
* Create new stream (id 23 weight 147 exclusive 1 depends from stream with id 21 connection ffff8be8eb760000) (picture *.png format, h_len 32 b_len 2892)
* Create new stream (id 25 weight 147 exclusive 1 depends from stream with id 23 connection ffff8be8eb760000) (picture *.png format, h_len 33 b_len 4451)
* Create new stream (id 27 weight 147 exclusive 1 depends from stream with id 25 connection ffff8be8eb760000) (picture *.png format, h_len 70 b_len 3469)
* Create new stream (id 29 weight 147 exclusive 1 depends from stream with id 27 connection ffff8be8eb760000) (picture *.png format, h_len 37 b_len 14710)
* Create new stream (id 31 weight 147 exclusive 1 depends from stream with id 29 connection ffff8be8eb760000) (picture *.png format, h_len 74 b_len 3962)
* Create new stream (id 33 weight 147 exclusive 1 depends from stream with id 31 connection ffff8be8eb760000) (picture *.png format, h_len 70 b_len 2682)
* Create new stream (id 35 weight 147 exclusive 1 depends from stream with id 33 connection ffff8be8eb760000) (picture *.png format, h_len 161 b_len 12739)
* Create new stream (id 37 weight 147 exclusive 1 depends from stream with id 35 connection ffff8be8eb760000) (picture *.png format, h_len 33 b_len 4462)
* Create new stream (id 39 weight 147 exclusive 1 depends from stream with id 37 connection ffff8be8eb760000) (picture *.png format, h_len 33 b_len 7344)
* Create new stream (id 41 weight 147 exclusive 1 depends from stream with id 39 connection ffff8be8eb760000) (picture *.svg format, h_len 46 b_len 3861)
* Create new stream (id 43 weight 147 exclusive 1 depends from stream with id 41 connection ffff8be8eb760000) (picture *.svg format, h_len 32 b_len 1057)
* Create new stream (id 45 weight 147 exclusive 1 depends from stream with id 43 connection ffff8be8eb760000) (picture *.svg format, h_len 32 b_len 1087)
* Create new stream (id 47 weight 147 exclusive 1 depends from stream with id 45 connection ffff8be8eb760000) (picture *.svg format, h_len 32 b_len 2865)
* Create new stream (id 49 weight 147 exclusive 1 depends from stream with id 47 connection ffff8be8eb760000) (picture *.svg format, h_len 32 b_len 2143)
* Create new stream (id 51 weight 147 exclusive 1 depends from stream with id 49 connection ffff8be8eb760000) (picture *.png format, h_len 75 b_len 376863)
* Create new stream (id 53 weight 147 exclusive 1 depends from stream with id 51 connection ffff8be8eb760000) (picture *.JFIF format, h_len 72 b_len 30950)
* Create new stream (id 55 weight 147 exclusive 1 depends from stream with id 53 connection ffff8be8eb760000) (picture *.png format, h_len 35 b_len 4604)
* Create new stream (id 57 weight 147 exclusive 1 depends from stream with id 55 connection ffff8be8eb760000) (picture *.JFIF format, h_len 49 b_len 11986)
* Create new stream (id 59 weight 147 exclusive 1 depends from stream with id 57 connection ffff8be8eb760000) (picture *.png format, h_len 32 b_len 1574)
* finished to send data for stream with id 21
* finished to send data for stream with id 27
* finished to send data for stream with id 33
* finished to send data for stream with id 15
* finished to send data for stream with id 17
* finished to send data for stream with id 19
* finished to send data for stream with id 11
* finished to send data for stream with id 9
* finished to send data for stream with id 23
* finished to send data for stream with id 25
* finished to send data for stream with id 31
* finished to send data for stream with id 37
* finished to send data for stream with id 39
* finished to send data for stream with id 41
* finished to send data for stream with id 43
* finished to send data for stream with id 45
* finished to send data for stream with id 49
* finished to send data for stream with id 59
* finished to send data for stream with id 55
* finished to send data for stream with id 57
* finished to send data for stream with id 7
* finished to send data for stream with id 13
* finished to send data for stream with id 29
* finished to send data for stream with id 35
* finished to send data for stream with id 47
* finished to send data for stream with id 51
* finished to send data for stream with id 53
* Create new stream (id 61 weight 220 exclusive 1 depends from stream with id 0 connection ffff8be8eb760000) (javascript code, h_len 44 b_len 191669)
* finished to send data for stream with id 61
* Create new stream (id 63 weight 220 exclusive 1 depends from stream with id 0 connection ffff8be8eb760000 (picture *.png format, h_len 51 b_len 2683)
* finished to send data for stream with id 63
* Create new stream (id 65 weight 220 exclusive 1 depends from stream with id 0 connection ffff8be8eb760000 (h_len 35 b_len 0, text)
* finished to send data for stream with id 65


## TODO
1. Use https://neerc.ifmo.ru/wiki/index.php?title=%D0%A4%D0%B8%D0%B1%D0%BE%D0%BD%D0%B0%D1%87%D1%87%D0%B8%D0%B5%D0%B2%D0%B0_%D0%BA%D1%83%D1%87%D0%B0 Fibonacci heap as a data structure for the weighted fair queue.
2. Send resources with the same priority (except JPEG) one by one (as it is implemented by Cloudfare).