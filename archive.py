
'''
mcv_img = cv2.imread('./mcv.png', 0)
mcv_img_gray = cv2.cvtColor(mcv_img, cv2.COLOR_BGR2GRAY)
mcv__img_rgb = cv2.cvtColor(mcv_img, cv2.COLOR_BGR2RGB)
'''
'''
mcv_img2 = cv2.imread('./mcv.png', 0)
template = cv2.imread('./mcv.png', 0)

w, h = mcv_img.shape[::-1]

print(w)
# All the 6 methods for comparison in a list
methods = ['cv2.TM_CCOEFF', 'cv2.TM_CCOEFF_NORMED', 'cv2.TM_CCORR',
            'cv2.TM_CCORR_NORMED', 'cv2.TM_SQDIFF', 'cv2.TM_SQDIFF_NORMED']
 
mcv_img = mcv_img2.copy()
method = eval('cv2.TM_CCOEFF')
# Apply template Matching
res = cv2.matchTemplate(mcv_img,template,method)
min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)

print(min_loc)
print(max_loc)
'''

'''
for meth in methods:
    mcv_img = mcv_img2.copy()
    method = eval(meth)
 
    # Apply template Matching
    res = cv2.matchTemplate(mcv_img,template,method)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)
 
    # If the method is TM_SQDIFF or TM_SQDIFF_NORMED, take minimum
    if method in [cv2.TM_SQDIFF, cv2.TM_SQDIFF_NORMED]:
        top_left = min_loc
    else:
        top_left = max_loc
 
    bottom_right = (top_left[0] + w, top_left[1] + h)
 
    cv2.rectangle(mcv_img,top_left, bottom_right, 255, 2)
 
    plt.subplot(121),plt.imshow(res,cmap = 'gray')
    plt.title('Matching Result'), plt.xticks([]), plt.yticks([])
    plt.subplot(122),plt.imshow(mcv_img,cmap = 'gray')
    plt.title('Detected Point'), plt.xticks([]), plt.yticks([])
    plt.suptitle(meth)
 
    plt.show()
'''