from vpt.video_processor import VideoProcessor


if __name__ == '__main__':
    #video_url = 'https://www.youtube.com/watch?v=v1kANcIh7KI'
    
    video_url = 'https://www.youtube.com/watch?v=hneQCPQ3mtA'
    #video_url = 'https://www.youtube.com/watch?v=H42otnJC2-g&t=40s'
    
    #video_url = 'https://www.youtube.com/watch?v=JGofyaVJQK0'
    #video_url = 'https://www.youtube.com/watch?v=VnMYmHSdHPs'
    #video_url = 'https://www.youtube.com/watch?v=YLD-lkxmqxs'
    #video_url = 'https://www.youtube.com/watch?v=H42otnJC2-g&t=40s'
    video_url = 'https://www.youtube.com/watch?v=8HQJaeN7d1w'
    
    
    
    parser = VideoProcessor()
    res = parser.process_video_from_url(video_url)

""" 20241223ARS
https://www.youtube.com/watch?v=hneQCPQ3mtA      Balıkesirli Vekil Meclis'te Kağıttan Uçak Uçurdu

https://www.youtube.com/watch?v=JGofyaVJQK0		İnanılmaz! Saraya Giden Emekli Derneği Başkanı Böyle Değişti_audio

https://www.youtube.com/watch?v=YLD-lkxmqxs		Bahçeli'nin Çağrısı Şekillenmeye Başladı

https://www.youtube.com/watch?v=v1kANcIh7KI		Davutoğlu'nun AKP Sözlerine Cemal Enginyurt Resti Çekti

https://www.youtube.com/watch?v=VnMYmHSdHPs		Ahmet El Şara Suriye'nin Yeni Yol Haritasını Açıkladı

https://www.youtube.com/watch?v=H42otnJC2-g&t=40s	İsrail Türkiye'ye karşı harekete geçti Rusya'dan tokat gibi yanıt geldi!

https://www.youtube.com/watch?v=8HQJaeN7d1w     Trump'ın Kürtler - Türkler Sözleri Gündem Oldu

https://www.youtube.com/watch?v=3FhBEjKGSx4     DNA TESTİ SONUCU!
"""